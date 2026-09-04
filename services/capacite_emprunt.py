from services.regles import TAUX_ENDETTEMENT, get_taux
from models.dossier import Dossier


def mensualite_max(dossier: Dossier):
    """
    Permet de déterminer quelle est la mensualité max 
    possible pour un emprunt immobilier
    """
    if not dossier.est_valide:
        raise ValueError("Le dossier doit contenir au moins un client")
    revenus = dossier.total_revenus
    charges = dossier.total_charges
    return max((revenus * TAUX_ENDETTEMENT) - charges, 0)


def capital_empruntable(mensualite, duree_annees):
    """
    A l'aide de la mensualité et de la durée, cette 
    fonction calcul le capital possible avec le taux 
    en vigueur selon la durée choisie
    """
    taux_annuel = get_taux(duree_annees)
    taux_mensuel = taux_annuel/100/12
    nb_mois = duree_annees*12
    if taux_mensuel == 0:
        return mensualite * nb_mois

    capital = mensualite * (1 - (1+taux_mensuel)**-nb_mois) / taux_mensuel
    return round(capital, 2)


def capital_empruntable_lisse(mensualite_p1, duree_p1_annees, mensualite_p2, duree_p2_annees, duree_annees):
    """
    Calcule le capital empruntable pour un prêt lissé à deux paliers de mensualité,
    au taux correspondant à la durée totale du prêt (un seul taux, une seule ligne
    de crédit — seul l'échéancier de remboursement change entre les deux phases).

    Phase 1 (différé PTZ, PTZ = 0€) : mensualite_p1 pendant duree_p1_annees,
    la capacité de remboursement totale est utilisée à 100% sur le crédit classique.
    Phase 2 (remboursement PTZ) : mensualite_p2 pendant duree_p2_annees,
    réduite du montant de la mensualité PTZ pour ne jamais dépasser la mensualité max.

    C'est la pratique bancaire réelle de lissage : on rembourse plus vite le crédit
    classique tant que le PTZ ne coûte rien, ce qui augmente le capital empruntable
    par rapport à une mensualité plate sur toute la durée.
    """
    if duree_p1_annees + duree_p2_annees != duree_annees:
        raise ValueError(
            "duree_p1_annees + duree_p2_annees doit être égal à duree_annees "
            "— la durée totale du prêt classique doit correspondre à la durée "
            "totale du PTZ (différé + remboursement)."
        )

    taux_annuel = get_taux(duree_annees)
    taux_mensuel = taux_annuel / 100 / 12
    n1 = duree_p1_annees * 12
    n2 = duree_p2_annees * 12

    if taux_mensuel == 0:
        return round(mensualite_p1 * n1 + mensualite_p2 * n2, 2)

    def facteur_annuite(n):
        return (1 - (1 + taux_mensuel) ** -n) / taux_mensuel


    capital = mensualite_p1 * facteur_annuite(n1) + \
        (mensualite_p2 * facteur_annuite(n2)) / (1 + taux_mensuel) ** n1

    return round(capital, 2)


def mensualite_pour_capital(capital, duree_annees):
    """
    Fonction inverse de capital_empruntable : à capital et durée donnés,
    quelle mensualité faut-il pour l'amortir au taux en vigueur ?
    """
    taux_annuel = get_taux(duree_annees)
    taux_mensuel = taux_annuel / 100 / 12
    nb_mois = duree_annees * 12
    if taux_mensuel == 0:
        return capital / nb_mois
    return capital * taux_mensuel / (1 - (1 + taux_mensuel) ** -nb_mois)


def cout_interets_equivalent_sans_ptz(montant_ptz, annees_remboursement):
    """
    Calcule les intérêts qu'aurait coûté le montant du PTZ s'il avait été
    financé par un crédit classique au taux en vigueur, sur la même durée
    que sa phase de remboursement réelle.
    """
    if montant_ptz <= 0:
        return 0
    mensualite_equiv = mensualite_pour_capital(montant_ptz, annees_remboursement)
    return round(mensualite_equiv * annees_remboursement * 12 - montant_ptz, 2)