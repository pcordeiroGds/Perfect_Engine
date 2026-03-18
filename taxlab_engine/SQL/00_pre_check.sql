
-- STRUCTURE
INSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname,testresult) SELECT "Structure_Eol",SUM(ABS(Eol-1)) FROM FEC
INSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname,testresult) SELECT "Structure_FieldCount",SUM(ABS(FieldCount-1)) FROM FEC
INSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname,testresult) SELECT "Structure_EmptyLine",SUM(EmptyLine) FROM FEC


-- LONGUEURS DES CHAMPS SECTION 4.3
INSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname,testresult) SELECT "Length_FEC",CASE COUNT(DISTINCT LineLength) WHEN 1 THEN "Fixed" ELSE "Variable" END FROM FEC
INSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname,testresult) SELECT "Length_JournalCode",CASE COUNT(DISTINCT LENGTH(JournalCode)) WHEN 1 THEN "Fixed" ELSE "Variable" END FROM FEC
INSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname,testresult) SELECT "Length_JournalLib",CASE COUNT(DISTINCT LENGTH(JournalLib)) WHEN 1 THEN "Fixed" ELSE "Variable" END FROM FEC
INSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname,testresult) SELECT "Length_EcritureNum",CASE COUNT(DISTINCT LENGTH(EcritureNum)) WHEN 1 THEN "Fixed" ELSE "Variable" END FROM FEC
INSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname,testresult) SELECT "Length_EcritureDate",CASE COUNT(DISTINCT LENGTH(EcritureDate)) WHEN 1 THEN "Fixed" ELSE "Variable" END FROM FEC
INSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname, testresult) SELECT 'Length_CompteNum', CASE COUNT(DISTINCT LENGTH(TRIM(CompteNum))) WHEN 1 THEN 'Fixed' ELSE 'Variable' END FROM FEC WHERE CompteNum IS NOT NULL AND TRIM(CompteNum) != ''; --claude
--Default query - INSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname,testresult) SELECT "Length_CompteLib",CASE COUNT(DISTINCT LENGTH(CompteLib)) WHEN 1 THEN "Fixed" ELSE "Variable" END FROM FEC WHERE CompteLib IS NOT NULL
--1st version query - INSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname,testresult) SELECT 'Length_CompteLib', CASE COUNT(DISTINCT LENGTH(NULLIF(TRIM(CompteLib), ''))) WHEN 1 THEN 'Fixed' ELSE 'Variable' END FROM FEC --agrego trim para solucionar problema
INSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname,testresult) SELECT 'Length_CompteLib', CASE COUNT(DISTINCT LENGTH(CompteLib)) WHEN 1 THEN 'Fixed' ELSE 'Variable' END FROM FEC WHERE CompteLib IS NOT NULL AND CompteLib != '';
--Default query - INSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname,testresult) SELECT "Length_CompAuxNum",CASE COUNT(DISTINCT LENGTH(CompAuxNum)) WHEN 1 THEN "Fixed" ELSE "Variable" END FROM FEC WHERE CompAuxNum IS NOT NULL
-- 1st version qeury - INSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname, testresult) SELECT 'Length_CompAuxNum', CASE COUNT(DISTINCT LENGTH(NULLIF(TRIM(CompAuxNum), ''))) WHEN 1 THEN 'Fixed' ELSE 'Variable' END FROM FEC; -- corregir testear
INSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname, testresult) SELECT 'Length_CompAuxNum', CASE COUNT(DISTINCT LENGTH(CompAuxNum)) WHEN 1 THEN 'Fixed' ELSE 'Variable' END FROM FEC WHERE CompAuxNum IS NOT NULL AND CompAuxNum != '';


-- Creo que default INSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname,testresult) SELECT "Length_CompAuxLib",CASE COUNT(DISTINCT LENGTH(CompAuxLib)) WHEN 1 THEN "Fixed" ELSE "Variable" END FROM FEC   --NO SE SI DIO FIXED POR EL DOCUMENTO O POR UN ERROR

INSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname, testresult) SELECT 'Length_CompAuxLib', CASE WHEN COUNT(*) = 0 THEN 'Variable' WHEN MIN(LENGTH(TRIM(REPLACE(REPLACE(CompAuxLib, CHAR(9),' '), CHAR(160),' ')))) = MAX(LENGTH(TRIM(REPLACE(REPLACE(CompAuxLib, CHAR(9),' '), CHAR(160),' ')))) THEN 'Fixed' ELSE 'Variable' END FROM FEC WHERE CompAuxLib IS NOT NULL AND TRIM(REPLACE(REPLACE(CompAuxLib, CHAR(9),' '), CHAR(160),' ')) <> '';
-- DEBUG: distribución de longitudes CompAuxLib (no se inserta en PRECHECK_STRUCTURE_TOTAUX)
--SELECT LENGTH(TRIM(CompAuxLib)) AS len, COUNT(*) AS n FROM FEC WHERE CompAuxLib IS NOT NULL AND TRIM(CompAuxLib) <> '' GROUP BY len ORDER BY n DESC;

--INSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname, testresult) SELECT 'Length_CompAuxLib', CASE COUNT(DISTINCT LENGTH(TRIM(CompAuxLib))) WHEN 1 THEN 'Fixed' ELSE 'Variable' END FROM FEC WHERE CompAuxLib IS NOT NULL AND TRIM(CompAuxLib) <> '';--gpt
--INSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname,testresult) SELECT "Length_CompAuxLib", CASE WHEN COUNT(CASE WHEN CompAuxLib IS NOT NULL AND CompAuxLib != '' THEN 1 END) <= 1 THEN "Variable" WHEN COUNT(DISTINCT LENGTH(CompAuxLib)) FILTER (WHERE CompAuxLib IS NOT NULL AND CompAuxLib != '') = 1 THEN "Fixed" ELSE "Variable" END FROM FEC;
--INSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname,testresult) SELECT "Length_CompAuxLib", CASE COUNT(DISTINCT LENGTH(TRIM(CompAuxLib))) WHEN 1 THEN "Fixed" ELSE "Variable" END FROM FEC WHERE CompAuxLib IS NOT NULL AND TRIM(CompAuxLib) != '';
--nofuncaINSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname,testresult) SELECT "Length_CompAuxLib",CASE COUNT(DISTINCT LENGTH(CompAuxLib)) WHEN 1 THEN "Fixed" ELSE "Variable" END FROM FEC WHERE CompAuxLib IS NOT NULL AND CompAuxLib != ''; --test cld
--INSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname, testresult) SELECT 'Length_CompAuxLib', CASE WHEN COUNT(DISTINCT LENGTH(NULLIF(TRIM(CompAuxLib), ''))) = 1 THEN 'Fixed' ELSE 'Variable' END FROM FEC; --deberia ignorar vacios y null
INSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname,testresult) SELECT "Length_PieceRef",CASE COUNT(DISTINCT LENGTH(PieceRef)) WHEN 1 THEN "Fixed" ELSE "Variable" END FROM FEC
INSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname,testresult) SELECT "Length_PieceDate",CASE COUNT(DISTINCT LENGTH(PieceDate)) WHEN 1 THEN "Fixed" ELSE "Variable" END FROM FEC
INSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname,testresult) SELECT "Length_EcritureLib",CASE COUNT(DISTINCT LENGTH(EcritureLib)) WHEN 1 THEN "Fixed" ELSE "Variable" END FROM FEC
INSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname,testresult) SELECT "Length_Debit",CASE COUNT(DISTINCT LENGTH(Debit)) WHEN 1 THEN "Fixed" ELSE "Variable" END FROM FEC
INSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname,testresult) SELECT "Length_Credit",CASE COUNT(DISTINCT LENGTH(Credit)) WHEN 1 THEN "Fixed" ELSE "Variable" END FROM FEC
--INSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname,testresult) SELECT "Length_Montant",CASE COUNT(DISTINCT LENGTH(Montant)) WHEN 1 THEN "Fixed" ELSE "Variable" END FROM FEC
INSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname, testresult) SELECT 'Length_Montant', CASE COUNT(DISTINCT LENGTH(NULLIF(TRIM(Montant), ''))) WHEN 1 THEN 'Fixed' ELSE 'Variable' END FROM FEC;--corregir testear
--Default query - INSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname,testresult) SELECT "Length_Sens",CASE COUNT(DISTINCT LENGTH(Sens)) WHEN 1 THEN "Fixed" ELSE "Variable" END FROM FEC WHERE Sens IS NOT NULL
INSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname,testresult) SELECT "Length_Sens",CASE COUNT(DISTINCT LENGTH(Sens)) WHEN 1 THEN "Fixed" ELSE "Variable" END FROM FEC WHERE Sens IS NOT NULL AND Sens != '';--test
-- Default query - INSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname,testresult) SELECT "Length_EcritureLet",CASE COUNT(DISTINCT LENGTH(EcritureLet)) WHEN 1 THEN "Fixed" ELSE "Variable" END FROM FEC WHERE EcritureLet IS NOT NULL
INSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname,testresult) SELECT "Length_EcritureLet",CASE COUNT(DISTINCT LENGTH(EcritureLet)) WHEN 1 THEN "Fixed" ELSE "Variable" END FROM FEC WHERE EcritureLet IS NOT NULL AND EcritureLet != '';--test
-- default query  INSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname,testresult) SELECT "Length_DateLet",CASE COUNT(DISTINCT LENGTH(DateLet)) WHEN 1 THEN "Fixed" ELSE "Variable" END FROM FEC
INSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname, testresult) SELECT 'Length_DateLet', CASE COUNT(DISTINCT LENGTH(TRIM(DateLet))) WHEN 1 THEN 'Fixed' ELSE 'Variable' END FROM FEC WHERE DateLet IS NOT NULL AND TRIM(DateLet) <> ''; --test
INSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname,testresult) SELECT "Length_ValidDate",CASE COUNT(DISTINCT LENGTH(ValidDate)) WHEN 1 THEN "Fixed" ELSE "Variable" END FROM FEC
-- Default query - INSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname,testresult) SELECT "Length_Montantdevise",CASE COUNT(DISTINCT LENGTH(Montantdevise)) WHEN 1 THEN "Fixed" ELSE "Variable" END FROM FEC WHERE Montantdevise IS NOT NULL
--claudeINSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname,testresult) SELECT "Length_Montantdevise",CASE COUNT(DISTINCT LENGTH(Montantdevise)) WHEN 1 THEN "Fixed" ELSE "Variable" END FROM FEC WHERE Montantdevise IS NOT NULL AND Montantdevise != ''; --test
INSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname, testresult) SELECT "Length_Montantdevise", CASE WHEN COUNT(DISTINCT LENGTH(TRIM(REPLACE(REPLACE(Montantdevise, CHAR(9), ' '), CHAR(160), ' ')))) = 1 THEN "Fixed" ELSE "Variable" END FROM FEC WHERE Montantdevise IS NOT NULL AND TRIM(REPLACE(REPLACE(Montantdevise, CHAR(9), ' '), CHAR(160), ' ')) <> '';
-- Default query - INSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname,testresult) SELECT "Length_Idevise",CASE COUNT(DISTINCT LENGTH(Idevise)) WHEN 1 THEN "Fixed" ELSE "Variable" END FROM FEC WHERE Idevise IS NOT NULL
-- INSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname,testresult) SELECT "Length_Idevise",CASE COUNT(DISTINCT LENGTH(Idevise)) WHEN 1 THEN "Fixed" ELSE "Variable" END FROM FEC WHERE Idevise IS NOT NULL AND Idevise != '';-- test
INSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname, testresult) SELECT "Length_Idevise", CASE WHEN COUNT(DISTINCT LENGTH(TRIM(REPLACE(REPLACE(Idevise, CHAR(9), ' '), CHAR(160), ' ')))) = 1 THEN "Fixed" ELSE "Variable" END FROM FEC WHERE Idevise IS NOT NULL AND TRIM(REPLACE(REPLACE(Idevise, CHAR(9), ' '), CHAR(160), ' ')) <> '';

-- CALCULS
INSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname,testresult) SELECT "SumCredit", SUM(C_Credit)/100.0 FROM FEC
INSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname,testresult) SELECT "SumDebit", SUM(C_Debit)/100.0 FROM FEC
INSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname,testresult) SELECT "SumMontantdevise", SUM(C_Montantdevise)/100.0 FROM FEC
INSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname,testresult) SELECT "SumClasse6", COALESCE((SUM(C_Debit-C_Credit))/100.0, 0.0) FROM FEC WHERE TRIM(CompteNum) LIKE '6%'
INSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname,testresult) SELECT "SumClasse7", COALESCE((SUM(C_Debit-C_Credit))/100.0, 0.0) FROM FEC WHERE TRIM(CompteNum) LIKE '7%'
INSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname,testresult) SELECT "ResultatComptable", (SELECT COALESCE((SUM(C_Debit-C_Credit))/100.0, 0.0) FROM FEC WHERE TRIM(CompteNum) LIKE '6%')+(SELECT COALESCE((SUM(C_Debit-C_Credit))/100.0, 0.0) FROM FEC WHERE TRIM(CompteNum) LIKE '7%')


--SELECT CASE WHEN COUNT(*) = 0 THEN 'Variable' WHEN MIN(LENGTH(TRIM(CompAuxLib))) = MAX(LENGTH(TRIM(CompAuxLib))) THEN 'Fixed' ELSE 'Variable' END AS result_now FROM FEC WHERE CompAuxLib IS NOT NULL AND TRIM(CompAuxLib) <> '';

--claude

-- DEBUG T_092
INSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname, testresult) SELECT 'DEBUG_T092_TOTAL', COUNT(*) FROM FEC WHERE (C_Debit<>0 OR C_Credit<>0) AND C_Montantdevise = 0
INSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname, testresult) SELECT 'DEBUG_T092_NULL', COUNT(*) FROM FEC WHERE (C_Debit<>0 OR C_Credit<>0) AND C_Montantdevise = 0 AND Montantdevise IS NULL
INSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname, testresult) SELECT 'DEBUG_T092_EMPTY', COUNT(*) FROM FEC WHERE (C_Debit<>0 OR C_Credit<>0) AND C_Montantdevise = 0 AND Montantdevise IS NOT NULL AND TRIM(Montantdevise) = ''
INSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname, testresult) SELECT 'DEBUG_T092_VALID', COUNT(*) FROM FEC WHERE (C_Debit<>0 OR C_Credit<>0) AND Montantdevise IS NOT NULL AND TRIM(Montantdevise) != '' AND C_Montantdevise = 0
INSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname, testresult) SELECT 'DEBUG_SUM_T092_PRECHECK', COALESCE(SUM(T_092), -1) FROM FEC

-- DEBUG T_093

INSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname, testresult) SELECT 'S1_07_13', COUNT(*) FROM FEC WHERE (C_Debit <> 0 OR C_Credit <> 0) AND C_Montantdevise = 0 AND Montantdevise IS NOT NULL AND TRIM(Montantdevise) <> ''
INSERT INTO PRECHECK_STRUCTURE_TOTAUX (testname, testresult) SELECT 'S1_07_10', COUNT(*) FROM FEC WHERE C_Montant <> 0 AND C_Montantdevise = 0 AND Montantdevise IS NOT NULL AND TRIM(Montantdevise) <> ''