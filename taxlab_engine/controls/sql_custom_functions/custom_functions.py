import re
import jellyfish


def regexp(needle: str, haystack: str, search=re.search) -> bool:  # type: ignore
    """Add regex function to sqlite"""
    return bool(re.search(needle, haystack))


# def determine_account_type(comptenum, c_montant):
#     """
#     alternative:
#     if (re.match('(^[23]|^486|^49[012346789]|^50[012345678]|^5[3456789]|^5100[245]01C)', comptenum) or
#         (re.match('(^509|^5[12]|^1[789]|^4[01234567]|^48[012345]|^495|^5000)', comptenum) and c_montant >= 0)):
#         return 'Assets'
#     elif (re.match('(^1[56]|^48[789]|^51100901C)', comptenum) or
#           (re.match('(^1[789]|^4[01234567]|^48[012345]|^509|^5[12]|^5000)', comptenum) and c_montant < 0)):
#           return 'Liabilities'
#     elif re.match('(^1[01234])', comptenum):
#           return 'Equity'
#     elif re.match('(^7)', comptenum):
#           return 'Revenue'
#     elif re.match('(^6)', comptenum):
#           return 'Expenses'
#     else:
#           return 'Undefined'

#     or
#     CASE WHEN comptenum REGEXP '^([23]|486|49[012346789]|50[012345678]|5[3456789]|5100[245]01C)' OR
#         comptenum REGEXP '^(509|5[12]|1[789]|4[01234567]|48[012345]|495|5000)' AND c_montant >= 0)
#     THEN 'Assets'
#     ELSE
#         CASE WHEN comptenum REGEXP '^(1[56]|48[789]|51100901C)' OR
#             comptenum REGEXP '^(1[789]|4[01234567]|48[012345]|509|5[12]|5000)' AND c_montant < 0)
#         THEN 'Liabilities'
#         ELSE
#             CASE WHEN comptenum REGEXP '^1[01234]' THEN 'Equity'
#             ELSE
#                 CASE WHEN comptenum REGEXP '^7' THEN 'Revenue'
#                 ELSE
#                     CASE WHEN comptenum REGEXP '^6' THEN 'Expenses' ELSE 'Undefined' END
#                 END
#             END
#         END
#     END
#     """
#     comptenum4 = comptenum[0:4]
#     comptenum8 = comptenum[0:8]
#     if (comptenum4 >= "2000" and comptenum4 <= "3999") or \
#             (comptenum4 >= "4860" and comptenum4 <= "4869") or \
#             (comptenum4 >= "4900" and comptenum4 <= "4949") or \
#             (comptenum4 >= "4960" and comptenum4 <= "4999") or \
#             (comptenum4 >= "5000" and comptenum4 <= "5089") or \
#             (comptenum4 >= "5300" and comptenum4 <= "5999") or \
#             ((comptenum4 >= "5090" and comptenum4 <= "5299") and \
#             ((c_montant > 0.00 or c_montant == 0.00) or c_montant == 0.00)) or \
#             ((comptenum4 >= "1700" and comptenum4 <= "1999") and \
#             ((c_montant > 0.00 or c_montant == 0.00) or c_montant == 0.00)) or \
#             ((comptenum4 >= "4000" and comptenum4 <= "4859") and \
#             ((c_montant > 0.00 or c_montant == 0.00) or c_montant == 0.00)) or \
#             ((comptenum4 >= "4950" and comptenum4 <= "4959") and \
#             ((c_montant > 0.00 or c_montant == 0.00) or c_montant == 0.00)) or \
#             ((comptenum4 == "5000") and \
#             ((c_montant > 0.00 or c_montant == 0.00) or c_montant == 0.00)) or \
#             comptenum8 == "5100201C" or comptenum8 == "5100401C" or comptenum8 == "5100501C":
#         account_type = 'Assets'
#     elif (comptenum4 >= "1500" and comptenum4 <= "1699") or \
#             (comptenum4 >= "1700" and comptenum4 <= "1999" and c_montant < 0.00) or \
#             (comptenum4 >= "4870" and comptenum4 <= "4899") or \
#             ((comptenum4 >= "1700" and comptenum4 <= "1999") and (c_montant < 0.00)) or \
#             ((comptenum4 >= "4000" and comptenum4 <= "4859") and (c_montant < 0.00)) or \
#             ((comptenum4 >= "5090" and comptenum4 <= "5299") and (c_montant < 0.00)) or \
#             (comptenum4 == "5000" and c_montant < 0.00) or comptenum == "51100901C":
#         account_type = 'Liabilities'
#     elif (comptenum4 >= "1000" and comptenum4 <= "1499"):
#         account_type = 'Equity'
#     elif (comptenum4 >= "7000" and comptenum4 <= "7999"):
#         account_type = 'Revenue'
#     elif (comptenum4 >= "6000" and comptenum4 <= "6999"):
#         account_type = 'Expenses'
#     else:
#         account_type = 'Undefined'
#     return account_type

# def determine_account_class(comptenum, c_montant):
#     """
#     Alternative
#     def determine_account_class2(comptenum, C_montant):
#     if re.match('^[23]', comptenum):
#         return 'Equity'
#     elif (re.match('^(15|48[789])', comptenum) or
#           (re.match('^(40[45679]|408[456789]|4[12367]|44[0123]|4440|48[012345]|509)', comptenum) and C_montant < 0)):
#           return 'Provision, accured and other liabilities, deferred income'
#     elif re.match('^16', comptenum):
#           return 'Long-term debt'
#     elif re.match('^(1[789]|45|495)', comptenum) and C_montant >= 0:
#           return 'Intercompany Assets'
#     elif re.match('^(1[789]|45|495)', comptenum) and C_montant < 0:
#           return 'Intercompany Liabilities'
#     elif re.match('^(20[01]|23[23456789]|280|290[12345])', comptenum):
#           return 'Intangible Assets'
#     elif re.match('^(2[12]|23[01]|2[489])', comptenum):
#           return 'Tangible Assets'
#     elif re.match('^(2[567]|29[6789])', comptenum):
#           return 'Financial Asset'
#     elif re.match('^3', comptenum):
#           return 'Inventories'
#     elif re.match('^44[56789]', comptenum):
#           return 'Indirect taxes'
#     elif (re.match('^(486|49[6789])', comptenum) or
#           (re.match('^(4[02367]|44[01234]|48[012345]|509)', comptenum) and C_montant >= 0)):
#           return 'Prepaid expenses, deferred charges and other assets'
#     elif (re.match('^49[01234]', comptenum) or
#           (re.match('^41', comptenum) and C_montant >= 0)):
#           return 'Account Receivables'
#     elif (re.match('^(5001|50[12345678]|5[3456789]|512YYYY$|5100[24]01C)', comptenum) or
#           (re.match('^5000', comptenum) and C_montant < 0) or
#           (re.match('^51', comptenum) and C_montant >= 0)):
#           return 'Cash'
#     elif ((re.match('^51', comptenum) and C_montant < 0) or comptenum == '5100401C'):
#           return 'Notes Payables'
#     elif re.match('^52', comptenum):
#           return 'Derivatives/Hedging/Commitements/Contingencies'
#     elif re.match('^(60[01237]|60[89][0123]|7[123])', comptenum):
#           return 'Cost of Sales'
#     elif re.match('^(60[456]|60[89][456789]|[67]8[012345]|79[012345])', comptenum):
#           return 'Administrative and Other Expenses'
#     elif re.match('^(65|68[6789])', comptenum):
#           return 'Other Taxes'
#     elif re.match('^64', comptenum):
#           return 'Payroll'
#     elif re.match('^65', comptenum):
#           return 'Other Expenses'
#     elif re.match('^66|686', comptenum):
#           return 'Financial Expenses'
#     elif re.match('^(67|68[789])', comptenum):
#           return 'Extraodinary Expenses'
#     elif re.match('^69', comptenum):
#           return 'Income Taxes'
#     elif re.match('^70', comptenum):
#           return 'Revenue/Sales'
#     elif re.match('^7[45]', comptenum):
#           return 'Other Income'
#     elif re.match('^(76|7[89]6)', comptenum):
#           return 'Financial Income'
#     elif re.match('^(77|7[89]7)', comptenum):
#           return 'Extraordinary Income'
#     else:
#           return 'Undefined'

#     or
#     CASE WHEN CompteNum REGEXP '^[23]' THEN 'Equity'
#     ELSE CASE WHEN (CompteNum REGEXP '^(15|48[789])' OR (CompteNum REGEXP '^(40[45679]|408[456789]|4[12367]|44[0123]|4440|48[012345]|509)' and C_montant < 0)) THEN 'Provision, accured and other liabilities, deferred income'
#     ELSE CASE WHEN CompteNum REGEXP '^16' THEN 'Long-term debt'
#     ELSE CASE WHEN CompteNum REGEXP '^(1[789]|45|495)' and C_montant >= 0 THEN 'Intercompany Assets'
#     ELSE CASE WHEN CompteNum REGEXP '^(1[789]|45|495)' and C_montant < 0 THEN 'Intercompany Liabilities'
#     ELSE CASE WHEN CompteNum REGEXP '^(20[01]|23[23456789]|280|290[12345])' THEN 'Intangible Assets'
#     ELSE CASE WHEN CompteNum REGEXP '^(2[12]|23[01]|2[489])' THEN 'Tangible Assets'
#     ELSE CASE WHEN CompteNum REGEXP '^(2[567]|29[6789])' THEN 'Financial Asset'
#     ELSE CASE WHEN CompteNum REGEXP '^3' THEN 'Inventories'
#     ELSE CASE WHEN CompteNum REGEXP '^44[56789]' THEN 'Indirect taxes'
#     ELSE CASE WHEN (CompteNum REGEXP '^(486|49[6789])' OR (CompteNum REGEXP '^(4[02367]|44[01234]|48[012345]|509)' and C_montant >= 0)) THEN 'Prepaid expenses, deferred charges and other assets'
#     ELSE CASE WHEN (CompteNum REGEXP '^49[01234]' OR (CompteNum REGEXP '^41' and C_montant >= 0)) THEN 'Account Receivables'
#     ELSE CASE WHEN (CompteNum REGEXP '^(5001|50[12345678]|5[3456789]|512YYYY$|5100[24]01C)' OR (CompteNum REGEXP '^5000' and C_montant < 0) OR (CompteNum REGEXP '^51' and C_montant >= 0)) THEN 'Cash'
#     ELSE CASE WHEN ((CompteNum REGEXP '^51' and C_montant < 0) or comptenum == '5100401C') THEN 'Notes Payables'
#     ELSE CASE WHEN CompteNum REGEXP '^52' THEN 'Derivatives/Hedging/Commitements/Contingencies'
#     ELSE CASE WHEN CompteNum REGEXP '^(60[01237]|60[89][0123]|7[123])' THEN 'Cost of Sales'
#     ELSE CASE WHEN CompteNum REGEXP '^(60[456]|60[89][456789]|[67]8[012345]|79[012345])' THEN 'Administrative and Other Expenses'
#     ELSE CASE WHEN CompteNum REGEXP '^(65|68[6789])' THEN 'Other Taxes'
#     ELSE CASE WHEN CompteNum REGEXP '^64' THEN 'Payroll'
#     ELSE CASE WHEN CompteNum REGEXP '^65' THEN 'Other Expenses'
#     ELSE CASE WHEN CompteNum REGEXP '^66|686' THEN 'Financial Expenses'
#     ELSE CASE WHEN CompteNum REGEXP '^(67|68[789])' THEN 'Extraodinary Expenses'
#     ELSE CASE WHEN CompteNum REGEXP '^69' THEN 'Income Taxes'
#     ELSE CASE WHEN CompteNum REGEXP '^70' THEN 'Revenue/Sales'
#     ELSE CASE WHEN CompteNum REGEXP '^7[45]' THEN 'Other Income'
#     ELSE CASE WHEN CompteNum REGEXP '^(76|7[89]6)' THEN 'Financial Income'
#     ELSE CASE WHEN CompteNum REGEXP '^(77|7[89]7)' THEN 'Extraordinary Income'
#     ELSE 'Undefined'
#     END END END END END END END END END END END END END END END END END END END END END END END END END END END
#     """
#     comptenum4 = comptenum[0:4]
#     comptenum8 = comptenum[0:8]
#     comptenum2 = comptenum[0:2]
#     comptenum3 = comptenum[0:3]
#     if (comptenum4 >= "2000" and comptenum4 <= "3999"):
#         account_class = 'Equity'
#     elif (comptenum4 >= "1500" and comptenum4 <= "1599") or \
#             (comptenum4 >= "4870" and comptenum4 <= "4899") or \
#             ((comptenum4 >= "4040" and comptenum4 <= "4079") and c_montant < 0.00) or \
#             ((comptenum4 >= "4084" and comptenum4 <= "4099") and c_montant < 0.00) or \
#             ((comptenum4 >= "4100" and comptenum4 <= "4199") and c_montant < 0.00) or \
#             ((comptenum4 >= "4200" and comptenum4 <= "4440") and c_montant < 0.00) or \
#             ((comptenum4 >= "4600" and comptenum4 <= "4859") and c_montant < 0.00) or \
#             ((comptenum4 >= "5090" and comptenum4 <= "5099") and c_montant < 0.00):
#         account_class = 'Provision, accured and other liabilities, deferred income'
#     elif (comptenum4 >= "1600" and comptenum4 <= "1699"):
#         account_class = 'Long-term debt'
#     elif ((comptenum4 >= "1700" and comptenum4 <= "1999") and (c_montant > 0.00 or c_montant == 0.00)) or \
#             ((comptenum4 >= "4500" and comptenum4 <= "4599") and (c_montant > 0.00 or c_montant == 0.00)) or \
#             ((comptenum4 >= "4950" and comptenum4 <= "4959") and (c_montant > 0.00 or c_montant == 0.00)):
#         account_class = 'Intercompany Assets'
#     elif ((comptenum4 >= "1700" and comptenum4 <= "1999") and c_montant < 0.00) or \
#             ((comptenum4 >= "4500" and comptenum4 <= "4599") and c_montant < 0.00) or \
#             ((comptenum4 >= "4950" and comptenum4 <= "4959") and c_montant < 0.00):
#         account_class = 'Intercompany Liabilities'
#     elif (comptenum4 >= "2000" and comptenum4 <= "2019") or \
#             (comptenum4 >= "2320" and comptenum4 <= "2399") or \
#             ((comptenum3 == "280" or comptenum3 == "290") and not
#             (comptenum4 >= "2960" and comptenum4 <= "2999")):
#         account_class = "Intangible Assets"
#     elif (comptenum4 >= "2100" and comptenum4 <= "2319") or \
#             (comptenum4 >= "2400" and comptenum4 <= "2499") or \
#             comptenum2 == "28" and comptenum2 == "29":
#         account_class = 'Tangible Assets'
#     elif (comptenum4 >= "2500" and comptenum4 <= "2799") or \
#             (comptenum4 >= "2960" and comptenum4 <= "2999"):
#         account_class = 'Financial Asset'
#     elif (comptenum4 >= "3000" and comptenum4 <= "3999"):
#         account_class = 'Inventories'
#     elif (comptenum4 >= "4450" and comptenum4 <= "4499"):
#         account_class = 'Indirect taxes'
#     elif (comptenum4 >= "4860" and comptenum4 <= "4869") or \
#             (comptenum4 >= "4960" and comptenum4 <= "4999") or \
#             ((comptenum4 >= "4000" and comptenum4 <= "4099") and (c_montant > 0.00 or c_montant == 0.00)) or \
#             ((comptenum4 >= "4200" and comptenum4 <= "4449") and (c_montant > 0.00 or c_montant == 0.00)) or \
#             ((comptenum4 >= "4600" and comptenum4 <= "4859") and (c_montant > 0.00 or c_montant == 0.00)) or \
#             ((comptenum4 >= "5090" and comptenum4 <= "5099") and (c_montant > 0.00 or c_montant == 0.00)):
#         account_class = 'Prepaid expenses, deferred charges and other assets'
#     elif (comptenum4 >= "4900" and comptenum4 <= "4949") or \
#             ((comptenum4 >= "4100" and comptenum4 <= "4199") and (c_montant > 0.00 or c_montant == 0.00)):
#         account_class = 'Account Receivables'
#     elif (comptenum4 == "5000" and (c_montant < 0.00)) or \
#             (comptenum4 >= "5001" and comptenum4 <= "5089") or \
#             ((comptenum4 >= "5100" and comptenum4 <= "5199") and (c_montant > 0.00 or c_montant == 0.00)) or \
#             (comptenum4 >= "5300" and comptenum4 <= "5999") or \
#             comptenum == "512YYYY" or comptenum8 == "5100201C" or \
#             comptenum8 == "5100401C":
#         account_class = 'Cash'
#     elif (comptenum4 == "5000" and c_montant < 0.00) or \
#             ((comptenum4 >= "5100" and comptenum4 <= "5199") and c_montant < 0.00) or \
#             comptenum == "51100901C":
#         account_class = 'Notes Payables'
#     elif (comptenum4 >= "5200" and comptenum4 <= "5299"):
#         account_class = 'Derivatives/Hedging/Commitements/Contingencies'
#     elif (comptenum4 >= "6000" and comptenum4 <= "6039") or \
#             (comptenum4 >= "6070" and comptenum4 <= "6083") or \
#             (comptenum4 >= "6090" and comptenum4 <= "6093"):
#         account_class = 'Cost of Sales'
#     elif (comptenum4 >= "6040" and comptenum4 <= "6069") or \
#             (comptenum4 >= "6084" and comptenum4 <= "6089") or \
#             (comptenum4 >= "6094" and comptenum4 <= "6299") or \
#             (comptenum4 >= "6800" and comptenum4 <= "6859") or \
#             (comptenum4 >= "7800" and comptenum4 <= "7859") or \
#             (comptenum4 >= "7900" and comptenum4 <= "7959"):
#         account_class = 'Administrative and Other Expenses'
#     elif (comptenum4 >= "6300" and comptenum4 <= "6399"):
#         account_class = 'Other Taxes'
#     elif (comptenum4 >= "6400" and comptenum4 <= "6499"):
#         account_class = 'Payroll'
#     elif (comptenum4 >= "6500" and comptenum4 <= "6599"):
#         account_class = 'Other Expenses'
#     elif (comptenum4 >= "6600" and comptenum4 <= "6699") or \
#             (comptenum4 >= "6860" and comptenum4 <= "6869"):
#         account_class = 'Financial Expenses'
#     elif (comptenum4 >= "6700" and comptenum4 <= "6799") or \
#             (comptenum4 >= "6870" and comptenum4 <= "6899"):
#         account_class = 'Extraordinary Expenses'
#     elif (comptenum4 >= "6900" and comptenum4 <= "6999"):
#         account_class = 'Income Taxes'
#     elif (comptenum4 >= "7000" and comptenum4 <= "7099"):
#         account_class = 'Revenue/Sales'
#     elif (comptenum4 >= "7100" and comptenum4 <= "7399"):
#         account_class = 'Cost of Sales'
#     elif (comptenum4 >= "7400" and comptenum4 <= "7599"):
#         account_class = 'Other Income'
#     elif (comptenum4 >= "7600" and comptenum4 <= "7699") or \
#             (comptenum4 >= "7860" and comptenum4 <= "7869") or \
#             (comptenum4 >= "7960" and comptenum4 <= "7969"):
#         account_class = 'Financial Income'
#     elif (comptenum4 >= "7700" and comptenum4 <= "7799") or \
#             (comptenum4 >= "7870" and comptenum4 <= "7899") or \
#             (comptenum4 >= "7970" and comptenum4 <= "7999"):
#         account_class = 'Extraodinary Income'
#     else:
#         account_class = 'Undefined'
#     return account_class


# def determine_v_code_rubrique_numero(
#     numero,
#     c_montant,
#     code_rubrique_debit,
#     formulaire_debit,
#     formulaire_credit,
#     code_rubrique_credit,
# ):
#     """ Alternative :
#     CASE WHEN Formulaire_débit!="2050" THEN "0" ELSE CASE WHEN Formulaire_crédit=="2050" THEN (CASE WHEN C_montant<0 THEN Code_rubrique_crédit ELSE Code_rubrique_débit END) ELSE (CASE WHEN C_montant<0 THEN "0" ELSE Code_rubrique_débit END) END END
#     """
#     if (
#         (formulaire_debit == numero)
#         and (formulaire_credit != numero)
#         and c_montant > 0
#     ):
#         v_code_rubrique_numero = code_rubrique_debit
#     elif (
#         (formulaire_debit != numero)
#         and (formulaire_credit == numero)
#         and c_montant < 0
#     ):
#         v_code_rubrique_numero = code_rubrique_credit
#     elif (formulaire_debit == numero) and (formulaire_credit == numero):
#         v_code_rubrique_numero = code_rubrique_debit
#     else:
#         v_code_rubrique_numero = 0
#     return v_code_rubrique_numero


# def determine_v_libelle_rubrique_numero(
#     numero,
#     c_montant,
#     libelle_rubrique_debit,
#     formulaire_debit,
#     formulaire_credit,
#     libelle_rubrique_credit,
# ):
#     """ Alternative :
#     CASE WHEN Formulaire_débit!="2050" THEN "0" ELSE CASE WHEN Formulaire_crédit=="2050" THEN (CASE WHEN C_montant<0 THEN Libellé_rubrique_crédit ELSE Libellé_rubrique_débit END) ELSE (CASE WHEN C_montant<0 THEN "0" ELSE Libellé_rubrique_débit END) END END
#     """
#     if (
#         (formulaire_debit == numero)
#         and (formulaire_credit != numero)
#         and c_montant > 0
#     ):
#         v_libelle_rubrique_numero = libelle_rubrique_debit
#     elif (
#         (formulaire_debit == numero)
#         and (formulaire_credit == numero)
#         and c_montant < 0
#     ):
#         v_libelle_rubrique_numero = libelle_rubrique_credit
#     elif (formulaire_debit == numero) and (formulaire_credit == numero):
#         v_libelle_rubrique_numero = libelle_rubrique_debit
#     else:
#         v_libelle_rubrique_numero = 0
#     return v_libelle_rubrique_numero


# def determine_v_libelle_rubrique_2059E_excel(libelle_rubrique_2059):
#     """
#     Alternative
#     CASE WHEN Libellé_rubrique_2059 IS NOT NULL AND LENGTH(Libellé_rubrique_2059)>0 THEN Libellé_rubrique_2059 ELSE 0 END
#     """
#     if libelle_rubrique_2059:
#         if (len(libelle_rubrique_2059) >= 1) and (
#             len(libelle_rubrique_2059) <= 254
#         ):
#             v_libelle_rubrique_2059E_excel = libelle_rubrique_2059
#     else:
#         v_libelle_rubrique_2059E_excel = 0
#     return v_libelle_rubrique_2059E_excel


# def determine_v_commentaire_2059E_excel(commentaire_2059):
#     """ Non used """
#     if commentaire_2059 and (len(commentaire_2059) >= 1) and (len(commentaire_2059) <= 254):
#         return commentaire_2059
#     else:
#         return 0


def detect_sounds_like(comptelib, libelle_compte_pcg):
    """post tests format"""
    if jellyfish.soundex(comptelib) == jellyfish.soundex(libelle_compte_pcg):
        return True
    else:
        return False


def determine_v_taux_change(
    v_montant_devise, v_debit, v_credit, montantdevise
):
    """post tests format"""
    if montantdevise != "" and (v_debit + v_credit) != "0.00":
        return abs(v_montant_devise / (v_debit + v_credit))
    else:
        return 1


if __name__ == "__main__":
    determine_v_libelle_rubrique_2059E_excel()
