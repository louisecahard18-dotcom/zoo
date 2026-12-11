

import csv
import os
from datetime import date, datetime

from PIL import Image, ImageOps



DOSSIER = os.path.dirname(os.path.abspath(__file__))
DOSSIER_DATA = os.path.join(DOSSIER, "data")
DOSSIER_IMAGES = os.path.join(DOSSIER, "images")

FICHIER_ANIMAUX = os.path.join(DOSSIER_DATA, "animaux.csv")
FICHIER_AGES = os.path.join(DOSSIER_DATA, "gamme_age.csv")
FICHIER_ORIGINE = os.path.join(DOSSIER_DATA, "origine.csv")
FICHIER_SATISFACTION = os.path.join(DOSSIER_DATA, "satisfaction.csv")
FICHIER_VISITEURS = os.path.join(DOSSIER_DATA, "visiteurs_par_jour.csv")
FICHIER_PARRAINAGES = os.path.join(DOSSIER_DATA, "parrainages.csv")
FICHIER_DONS = os.path.join(DOSSIER_DATA, "dons.csv")
FICHIER_MAILS = os.path.join(DOSSIER_DATA, "mails_envoyes.txt")
FICHIER_COMMENTAIRES = os.path.join(DOSSIER_DATA, "commentaires.csv")
DOSSIER_PHOTOS_VISITEURS = os.path.join(DOSSIER_DATA, "photos_visiteurs")
FICHIER_CREDITS = os.path.join(DOSSIER_IMAGES, "credits.csv")


COLONNES_ANIMAUX = ["id", "nom", "espece", "nom_scientifique", "classification",
                    "age", "nombre", "sante", "regime", "origine", "poids",
                    "statut_uicn", "description", "wikipedia"]
COLONNES_AGES = ["id_visite", "date_visite", "genre", "tranche_age"]
COLONNES_ORIGINE = ["id_visite", "date_visite", "pays"]
COLONNES_SATISFACTION = ["id_visite", "date_visite", "note_proprete",
                         "note_infrastructures", "note_globale"]
COLONNES_VISITEURS = ["id_visite", "date_visite", "nombre_visiteurs"]
COLONNES_PARRAINAGES = ["date", "id_animal", "animal", "montant", "email"]
COLONNES_DONS = ["date", "montant", "email"]
COLONNES_COMMENTAIRES = ["id", "date", "id_animal", "texte", "photos", "likes"]

SEPARATEUR = ";"


NOM_DU_ZOO = "Zoo de la Canopée"
MONTANT_PARRAINAGE = 5          # euros par mois

CLASSIFICATIONS = ["Mammifère", "Oiseau", "Reptile", "Amphibien", "Poisson"]

ETATS_SANTE = ["Bonne santé", "Sous surveillance", "Malade", "Blessé",
               "En convalescence", "Gestante"]

GENRES = ["Femme", "Homme", "Autre", "Ne souhaite pas répondre"]

TRANCHES_AGE = ["Moins de 12 ans", "12-17 ans", "18-25 ans", "26-40 ans",
                "41-60 ans", "Plus de 60 ans"]


PAYS = ["France", "Belgique", "Suisse", "Luxembourg", "Allemagne", "Espagne", "Italie",
        "Royaume-Uni", "Pays-Bas", "Portugal", "États-Unis", "Canada", "Autre"]


COMPTES_ADMIN = {
    "admin": "zoo2026",
    "soigneur": "girafe",
}


def verifier_identifiants(utilisateur, mot_de_passe):
    
    return utilisateur in COMPTES_ADMIN and COMPTES_ADMIN[utilisateur] == mot_de_passe



def lire_csv(fichier):
    if not os.path.exists(fichier):
        return []
    try:
        # utf-8-sig : accepte aussi les fichiers enregistrés par Excel avec un petit code au début
        with open(fichier, "r", encoding="utf-8-sig", newline="") as f:
            lignes = list(csv.DictReader(f, delimiter=SEPARATEUR))
    except UnicodeDecodeError:
        # fichier réenregistré par Excel en « CSV » simple : les accents sont en cp1252
        with open(fichier, "r", encoding="cp1252", newline="") as f:
            lignes = list(csv.DictReader(f, delimiter=SEPARATEUR))
    # Excel ajoute parfois des lignes vides (;;;;) : on les ignore
    return [l for l in lignes if any(l.values())]


def ecrire_csv(fichier, colonnes, lignes):
    os.makedirs(os.path.dirname(fichier), exist_ok=True)
    with open(fichier, "w", encoding="utf-8", newline="") as f:
        ecrivain = csv.DictWriter(f, fieldnames=colonnes, delimiter=SEPARATEUR,
                                  extrasaction="ignore")
        ecrivain.writeheader()
        ecrivain.writerows(lignes)


def ajouter_ligne_csv(fichier, colonnes, ligne):
    # on relit tout puis on réécrit tout : le fichier redevient propre même si Excel l'a modifié
    lignes = lire_csv(fichier)
    lignes.append(ligne)
    ecrire_csv(fichier, colonnes, lignes)


def lire_date(texte):
    # accepte 2026-11-09 (notre format) et 09/11/2026 (format d'Excel en français)
    texte = texte.strip().split(" ")[0]
    for forme in ("%Y-%m-%d", "%d/%m/%Y", "%d/%m/%y"):
        try:
            return datetime.strptime(texte, forme).date()
        except ValueError:
            pass
    return date.today()


def en_nombre(texte):
    # accepte 5.5 et 5,5 (Excel en français écrit la virgule)
    return float(str(texte).replace(",", "."))


def prochain_id_visite():
   
    ids = [int(l["id_visite"]) for l in lire_csv(FICHIER_VISITEURS)
           if l["id_visite"].isdigit()]
    return max(ids, default=0) + 1


def enregistrer_avis(avis):
    
    id_visite = prochain_id_visite()
    date = avis["date_visite"]

    ajouter_ligne_csv(FICHIER_AGES, COLONNES_AGES, {
        "id_visite": id_visite, "date_visite": date,
        "genre": avis["genre"], "tranche_age": avis["tranche_age"]})
    ajouter_ligne_csv(FICHIER_ORIGINE, COLONNES_ORIGINE, {
        "id_visite": id_visite, "date_visite": date, "pays": avis["pays"]})
    ajouter_ligne_csv(FICHIER_SATISFACTION, COLONNES_SATISFACTION, {
        "id_visite": id_visite, "date_visite": date,
        "note_proprete": avis["note_proprete"],
        "note_infrastructures": avis["note_infrastructures"],
        "note_globale": avis["note_globale"]})
    ajouter_ligne_csv(FICHIER_VISITEURS, COLONNES_VISITEURS, {
        "id_visite": id_visite, "date_visite": date,
        "nombre_visiteurs": avis["nombre_visiteurs"]})
    return id_visite






class Animal:
   

    def __init__(self, ligne):
        
        self.id = int(ligne["id"])
        self.nom = ligne["nom"]
        self.espece = ligne["espece"]
        self.nom_scientifique = ligne["nom_scientifique"]
        self.classification = ligne["classification"]
        self.age = int(ligne["age"])
        self.nombre = int(ligne["nombre"])
        self.sante = ligne["sante"]
        self.regime = ligne["regime"]
        self.origine = ligne["origine"]
        self.poids = ligne["poids"]
        self.statut_uicn = ligne["statut_uicn"]
        self.description = ligne["description"]
        self.wikipedia = ligne["wikipedia"]

    def en_dictionnaire(self):
        
        return {col: getattr(self, col) for col in COLONNES_ANIMAUX}

    def chemin_photo(self):
        
        return os.path.join(DOSSIER_IMAGES, f"{self.id}.png")

    def chemin_grande_photo(self):
        return os.path.join(DOSSIER_IMAGES, "grandes", f"{self.id}.png")

    def photos_exclusives(self):
        return [os.path.join(DOSSIER_IMAGES, "exclusives", f"{self.id}_{k}.jpg")
                for k in (1, 2, 3)]

    def __repr__(self):
        return f"Animal({self.nom}, {self.espece})"


class Zoo:
    

    def __init__(self):
        self.animaux = []
        self.charger()

    
    def charger(self):
        self.animaux = [Animal(l) for l in lire_csv(FICHIER_ANIMAUX)]

    def sauvegarder(self):
        ecrire_csv(FICHIER_ANIMAUX, COLONNES_ANIMAUX,
                   [a.en_dictionnaire() for a in self.animaux])

    
    def nom_existe(self, nom, sauf=None):
        
        for a in self.animaux:
            if a.nom.lower() == nom.lower() and a is not sauf:
                return True
        return False

    def filtrer(self, classification=None, sante=None):
       
        resultat = []
        for a in self.animaux:
            if classification and a.classification != classification:
                continue
            if sante and a.sante != sante:
                continue
            resultat.append(a)
        return resultat


def email_valide(email):
    return " " not in email and "@" in email and "." in email.split("@")[-1]


def parrains(animal):
    return [l["email"] for l in lire_csv(FICHIER_PARRAINAGES) if l["id_animal"] == str(animal.id)]


def enregistrer_parrainage(animal, email):
    ajouter_ligne_csv(FICHIER_PARRAINAGES, COLONNES_PARRAINAGES, {
        "date": date.today().isoformat(), "id_animal": animal.id, "animal": animal.nom,
        "montant": MONTANT_PARRAINAGE, "email": email})


def nombre_de_mois(date_debut):
    # nombre de mensualités déjà payées depuis le début du parrainage (renouvelé chaque mois)
    debut = lire_date(date_debut)
    aujourdhui = date.today()
    mois = (aujourdhui.year - debut.year) * 12 + aujourdhui.month - debut.month
    if aujourdhui.day >= debut.day:
        mois = mois + 1
    return mois


def enregistrer_don(montant, email):
    ajouter_ligne_csv(FICHIER_DONS, COLONNES_DONS, {
        "date": date.today().isoformat(), "montant": montant, "email": email})


def credit_photo(chemin):
    # "Photo : auteur (licence)" pour respecter la licence des photos de Wikimedia
    nom = os.path.basename(chemin)
    for l in lire_csv(FICHIER_CREDITS):
        if l["fichier"] == nom:
            return f"Photo : {l['auteur']} ({l['licence']})"
    return ""


def commentaires(animal):
    # les commentaires de l'animal, le plus récent en premier
    lignes = [l for l in lire_csv(FICHIER_COMMENTAIRES) if l["id_animal"] == str(animal.id)]
    return lignes[::-1]


def ajouter_commentaire(animal, texte, fichiers):
    lignes = lire_csv(FICHIER_COMMENTAIRES)
    numero = max([int(l["id"]) for l in lignes], default=0) + 1
    # les photos (jpg, png, gif...) sont converties en png réduit dans data/photos_visiteurs,
    # sous le nom 3_1.png, 3_2.png...
    os.makedirs(DOSSIER_PHOTOS_VISITEURS, exist_ok=True)
    noms = []
    for i, fichier in enumerate(fichiers, start=1):
        nom = f"{numero}_{i}.png"
        image = ImageOps.exif_transpose(Image.open(fichier))     # remet la photo à l'endroit
        if image.mode not in ("RGB", "RGBA"):
            image = image.convert("RGBA")
        image.thumbnail((800, 800))                                # 800 pixels maximum
        image.save(os.path.join(DOSSIER_PHOTOS_VISITEURS, nom))
        noms.append(nom)
    ajouter_ligne_csv(FICHIER_COMMENTAIRES, COLONNES_COMMENTAIRES, {
        "id": numero, "date": date.today().strftime("%d/%m/%Y"), "id_animal": animal.id,
        "texte": texte, "photos": "|".join(noms), "likes": 0})


def aimer_commentaire(numero):
    # ajoute un j'aime et renvoie le nouveau nombre de j'aime
    lignes = lire_csv(FICHIER_COMMENTAIRES)
    nombre = 0
    for l in lignes:
        if l["id"] == str(numero):
            l["likes"] = int(l["likes"]) + 1
            nombre = l["likes"]
    ecrire_csv(FICHIER_COMMENTAIRES, COLONNES_COMMENTAIRES, lignes)
    return nombre


def supprimer_commentaire(commentaire):
    for nom in commentaire["photos"].split("|"):
        chemin = os.path.join(DOSSIER_PHOTOS_VISITEURS, nom)
        if nom != "" and os.path.exists(chemin):
            os.remove(chemin)
    lignes = [l for l in lire_csv(FICHIER_COMMENTAIRES) if l["id"] != commentaire["id"]]
    ecrire_csv(FICHIER_COMMENTAIRES, COLONNES_COMMENTAIRES, lignes)
