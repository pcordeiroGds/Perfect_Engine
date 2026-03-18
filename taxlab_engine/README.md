# TaxLab

Fonctionnement :

python autofec2.py fichierFEC.txt

Fichiers requis pour le fonctionnement :

DO_NOT_REMOVE_MEMO_PARAM.txt
Ce fichier - strictement identique à celui utilisé par l'autre programme python générant un rapport Word depuis les résultats ACL - est utilisé pour communiquer les paramètres au programme tels que nom de société, date ouverte/clôture etc.

DO_NOT_REMOVE_TEMPLATE_FR.docx
DO_NOT_REMOVE_TEMPLATE_EN.docx
Ces deux templates sont ceux utilisés par le programme évoqué ci-dessous. Le choix de l'un ou l'autre (anglais ou français) se fait en fonction de la langue communiquée dans le fichier DO_NOT_REMOVE_MEMO_PARAM.txt.

1_revue_format.sql
Ce fichier comprend les requêtes SQL exécutées par le programme. Elles sont exécutées dans l'ordre et peuvent être modifiées.

taxlab.log
Ce fichier se génère de lui-même et comprend un log des opérations effectuées par le programme.

