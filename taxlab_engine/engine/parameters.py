from engine.db_connect import Connector
from typing import Dict


def retrieve_queue(jobid) -> Dict[str, str]:
    """Get the parameters from the queue"""

    with Connector("perfect_queue.db", strategy="Sqlite") as conn:
        query = "SELECT nom_societe,date_ouverture,date_cloture,report_nouveau,langue,pieceref,piecedate FROM jobs WHERE id=?"
        res = conn.execute(query, (jobid,)).fetchone()

    cfg = {
        "cfg_nom_societe": res[0],
        "cfg_date_ouverture": res[1],
        "cfg_date_cloture": res[2],
        "cfg_report_nouveau": res[3],
        "cfg_langue": res[4],
        "cfg_pieceref": res[5],
        "cfg_piecedate": res[6],
    }

    return cfg


def retrieve_cfg(params: str) -> Dict[str, str]:
    """Get the parameters from the cfg file"""

    with open(params, "r") as file:
        for line in file:
            par = line.strip().split("|")  # strip for EOL

    cfg = {
        "cfg_nom_societe": par[0],
        "cfg_date_ouverture": par[2],
        "cfg_date_cloture": par[3],
        "cfg_report_nouveau": par[10],
        "cfg_langue": par[12],
        "cfg_pieceref": par[13],
        "cfg_piecedate": par[14],
    }

    return cfg


def store_parameters(cfg: Dict[str, str], dbname: str) -> None:
    """Ajout des parametres dans la BDD"""

    with Connector(dbname) as conn:
        for element in cfg:
            query = "INSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname, testresult) VALUES (?,?)"
            conn.execute(query, (element, cfg[element]))
            # log_event("Storing %s='%s' from %s" % (element, cfg[element], params), jobid)
