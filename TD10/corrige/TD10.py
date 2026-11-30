import csv
import datetime
import requests
from pprint import pprint
import json
import os


def get_etapes(fichier_description_epreuves):
    with open(fichier_description_epreuves,"r") as fp : 
        contenu = json.load(fp)
    etapes = contenu["etapes"]
    etapes_distance = {}
    for e in etapes:
        borne_depart = e["depart"]["borne"]
        borne_arrivee = e["arrivee"]["borne"]
        etapes_distance[e["code_etape"]] = {
            "borne_depart": borne_depart,
            "borne_arrivee": borne_arrivee
        }
    return etapes_distance

def validations_equipes(fichier_validation_badge):
    pos_equipes = {}
    with open(fichier_validation_badge, "r") as fp:
        reader = csv.DictReader(fp, delimiter=";")
        for row in reader:
            if row["equipe_id"] not in pos_equipes.keys():
                pos_equipes[row["equipe_id"]] = {}
            # pos_equipes[row["equipe_id"]][row["borne_id"]] = row["date"]
            pos_equipes[row["equipe_id"]][row["borne_id"]] = datetime.datetime.strptime(row["date"], "%d/%m/%Y %H:%M")
    return pos_equipes

def duree_par_etape(pos_equipes, etapes):
    durees = {}
    for code_etape, e in etapes.items():
        borne_depart = e["borne_depart"]
        borne_arrivee = e["borne_arrivee"]
        liste_durees = []
        for equipe_id, equipe_infos in pos_equipes.items():
            duree_etape = equipe_infos[borne_arrivee] - equipe_infos[borne_depart]
            liste_durees.append((equipe_id, duree_etape))
        durees[code_etape] = liste_durees
    return durees

def get_noms_equipes():
    with open("rennes2express.json","r") as fp : 
            contenu = json.load(fp)
    equipes = contenu["equipes"]
    noms_equipes = {}
    for eq_id, infos in equipes.items():
        noms_equipes[eq_id] = infos["nom"]
    return noms_equipes

def duree_totale_par_equipe(durees):
    totaux = {}
    for liste_etape in durees.values():
        for equipe, temps in liste_etape:
            totaux[equipe] = totaux.get(equipe, datetime.timedelta(seconds=0)) + temps
    return totaux

def vainqueurs(durees_totales):
    equipes = get_noms_equipes()
    temps_min = max(durees_totales.values())
    equipe_vainqueur_id = None
    for equipe, temps in durees_totales.items():
        if temps <= temps_min:
            equipe_vainqueur_id = equipe
            temps_min = temps
    return equipes[equipe_vainqueur_id]

os.chdir("TD10/donnees")

etapes = get_etapes("rennes2express.json")
pprint(etapes)

equipes = validations_equipes("validation_badge.csv")
pprint(equipes)

durees = duree_par_etape(equipes, etapes)
pprint(durees)

durees_totales = duree_totale_par_equipe(durees)
pprint(durees_totales)

print(vainqueurs(durees_totales))

