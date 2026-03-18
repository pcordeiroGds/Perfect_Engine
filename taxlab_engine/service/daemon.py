"""This script manages the TaxLab queue"""

import os
import queue
import re
import time
from datetime import datetime
from multiprocessing import Process, Queue, freeze_support
from typing import List

from controls.fec_analysis import new_process, create_synthese
from engine.db_connect import Connector
from engine.global_constants import GConstants
from engine.log import log_event, timeit


class Daemon:
    def __init__(self):
        self.constants = GConstants()
        self.launch_service()

    def launch_service(self):
        freeze_support()

        self.preclean()

        self.q: Queue = Queue()
        self.running_jobs: List[int] = []

        print("Working directory: %s" % self.constants.WORKDIR)
        print("Processes: %s" % self.constants.WORKERS)

        while True:
            print(
                "\n%s - Looking for new files"
                % datetime.now().strftime("%H:%M:%S")
            )
            self.check_jobs(self.constants.WORKDIR, self.constants.WORKFORMAT)
            self.process_queue()
            self.check_pipeline()
            time.sleep(10)

    def check_jobs(self, work_dir: str, work_format: str) -> None:
        """Processes the queue"""

        counter = 0
        for root, dirs, files in os.walk(work_dir):  # pylint: disable=W0612
            for eachfile in files:
                if eachfile.endswith(tuple(work_format)):
                    if bool(
                        re.search(
                            r".*(?<!\.db)(?<!\.xls)(?<!\.docx)(?<!\.db-journal)$",
                            eachfile,
                        )
                    ):

                        fecfile = os.path.join(root, eachfile)
                        modif_time = datetime.utcfromtimestamp(
                            os.path.getmtime(fecfile)
                        ).strftime("%Y-%m-%d %H:%M:%S")
                        filesize = os.path.getsize(fecfile)

                        with Connector(self.constants.DB_FILE, strategy="Sqlite") as conn:
                            query = "SELECT id, status, modified FROM jobs WHERE file=? LIMIT 1"
                            param = (fecfile,)
                            res = conn.execute(query, param).fetchall()

                            if len(res) == 0:

                                query2 = "INSERT INTO jobs (file,queued,modified,status,priority,filesize) VALUES (?,?,?,?,?,?)"
                                param2 = (
                                    fecfile,
                                    datetime.now().strftime(
                                        "%Y-%m-%d %H:%M:%S"
                                    ),
                                    modif_time,
                                    0,
                                    5,
                                    filesize,
                                )
                                conn.execute(query2, param2)
                                counter += 1

                            elif (
                                res[0][1] in (0, 1) and res[0][2] != modif_time
                            ):
                                query2 = "UPDATE jobs SET file=?, queued=?, modified=?, filesize=? WHERE id=?"
                                param2 = (
                                    fecfile,
                                    datetime.now().strftime(
                                        "%Y-%m-%d %H:%M:%S"
                                    ),
                                    modif_time,
                                    filesize,
                                    res[0][0],
                                )
                                conn.execute(query2, param2)
                                counter += 1

        print("           %s new files(s) discovered" % counter)

    def pick_newjobs(self, limit: int) -> List:
        """Retourne N jobs à traiter"""
        with Connector(self.constants.DB_FILE, strategy="Sqlite") as conn:
            query = "SELECT id,file FROM jobs WHERE status=1 AND nom_societe IS NOT NULL AND date_ouverture IS NOT NULL AND date_cloture IS NOT NULL and report_nouveau IS NOT NULL AND langue IS NOT NULL and pieceref IS NOT NULL AND piecedate IS NOT NULL ORDER BY priority, queued"
            res = conn.execute(query).fetchall()
        print("           %s job(s) to process" % len(res))
        return res[:limit]

    def lock_job(self, jobid: int) -> None:
        """Verouille le job en cours de traitement"""
        with Connector(self.constants.DB_FILE, strategy="Sqlite") as conn:
            query = "UPDATE jobs SET status=2 WHERE id=%s" % jobid
            conn.execute(query)

    def process_queue(self) -> None:
        """Process the queue"""
        # global q
        limit = self.constants.WORKERS - len(self.running_jobs)
        new_jobs = self.pick_newjobs(limit)

        for job in new_jobs:
            print(
                "           Adding %s to the queue (job #%s)"
                % (job[1], job[0])
            )
            p = Process(
                target=self.process_onejob, args=(job[0], job[1], self.q)
            )
            p.start()
            self.running_jobs.append(job[0])
            self.lock_job(job[0])
        print("           %s job(s) in the queue" % len(self.running_jobs))

    def check_pipeline(self) -> None:
        """Check la queue du multiprocessing et update la queue (un job à la fois)"""
        try:
            res = self.q.get(timeout=1)
        except queue.Empty:
            res = None

        if res:
            with Connector(self.constants.DB_FILE, strategy="Sqlite") as conn:
                query = "UPDATE jobs SET status=?,started=?,endtime=?, report_precheck=?, report_format=? WHERE id=?"
                param = (
                    res["status"],
                    res["start"],
                    res["end"],
                    res["report_precheck"],
                    res["report_format"],
                    res["id"],
                )
                conn.execute(query, param)
            self.running_jobs.remove(res["id"])
            print(
                "           Job #%s done (code %s)"
                % (res["id"], res["status"])
            )

    @timeit
    def process_onejob(
        self, job_id: int, fecfile: str, jobs_queue: Queue
    ) -> None:
        """Process one job"""
        started = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        try:
            status, report_precheck, report_format = new_process(
                fecfile, job_id
            )
            create_synthese(fecfile)
        except Exception as e:
            status = 8
            report = None
            report_precheck = None
            report_format = None
            print(f"           Job #{job_id} error: {e}")
            log_event(f"           Job #{job_id} error: {e}", job_id)
        finally:
            Connector(fecfile).close()

        result = {
            "id": job_id,
            "start": started,
            "end": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "status": status,
            "report_precheck": report_precheck,
            "report_format": report_format,
        }
        jobs_queue.put(result)

    def preclean(self) -> None:
        """En cas de redémarrage forcé, remet les jobs en cours à paramétré"""

        db_exists = os.path.isfile(self.constants.DB_FILE)
        with Connector(self.constants.DB_FILE, strategy="Sqlite") as conn:
            if not db_exists:
                query = "CREATE TABLE jobs (id INTEGER PRIMARY KEY AUTOINCREMENT, file TEXT, filesize INTEGER, modified TEXT, queued TEXT, started TEXT, endtime TEXT, priority INTEGER, status INTEGER, nom_societe TEXT, date_ouverture TEXT, date_cloture TEXT, report_nouveau TEXT, langue TEXT, pieceref TEXT, piecedate TEXT, report_precheck TEXT, report_format TEXT)"
                conn.execute(query)
            conn.execute("UPDATE jobs SET status=1 WHERE status=2")


