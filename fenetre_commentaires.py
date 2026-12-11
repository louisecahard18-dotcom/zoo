import tkinter as tk
from tkinter import filedialog, messagebox

from PIL import Image

from donnees import commentaires, ajouter_commentaire, aimer_commentaire
from style import (BEIGE, CREME, NOIR, VERT_PALE, BEIGE_FONCE,
                   SOUS_TITRE, GRAS, PETIT, PETIT_GRAS,
                   Bouton, carte, champ_texte, carte_commentaire)


class ZoneCommentaires(tk.Frame):

    def __init__(self, parent, animal):
        super().__init__(parent, bg=BEIGE)
        self.animal = animal
        self.photos = []        # les photos choisies pour le prochain commentaire
        self.images = []        # les photos affichées (il faut les garder en mémoire)
        self.deja_aime = []     # les commentaires déjà aimés pendant cette visite

        # le formulaire
        formulaire = carte(self, padx=20, pady=14)
        formulaire.pack(fill="x")
        tk.Label(formulaire, text=f"Photos et commentaires sur {animal.nom}", font=SOUS_TITRE,
                 bg=CREME, fg=NOIR).pack(anchor="w")
        tk.Label(formulaire, text="Votre commentaire (300 caractères maximum)", font=GRAS,
                 bg=CREME, fg=NOIR).pack(anchor="w", pady=(10, 0))
        self.texte = champ_texte(formulaire, largeur=95)
        self.texte.pack(anchor="w", pady=(4, 10))

        ligne_photos = tk.Frame(formulaire, bg=CREME)
        ligne_photos.pack(fill="x")
        Bouton(ligne_photos, "Ajouter des photos (3 maximum)", self.choisir_photos,
               couleur=BEIGE_FONCE).pack(side="left")
        self.info_photos = tk.Label(ligne_photos, text="Aucune photo", font=PETIT, bg=CREME,
                                    fg=NOIR)
        self.info_photos.pack(side="left", padx=12)
        Bouton(ligne_photos, "Publier", self.publier).pack(side="right")

        # la liste des commentaires
        self.titre_liste = tk.Label(self, font=GRAS, bg=BEIGE, fg=NOIR)
        self.titre_liste.pack(anchor="w", pady=(14, 0))
        self.liste = tk.Frame(self, bg=BEIGE)
        self.liste.pack(fill="x")
        self.afficher_liste()

    def choisir_photos(self):
        types = [("Images", "*.png *.jpg *.jpeg *.gif *.bmp *.webp *.tif *.tiff")]
        fichiers = filedialog.askopenfilenames(parent=self, title="Choisir 3 photos au maximum",
                                               filetypes=types)
        if len(fichiers) > 3:
            messagebox.showwarning("Photos", "Vous pouvez mettre 3 photos au maximum.",
                                   parent=self)
            return
        for fichier in fichiers:
            try:
                Image.open(fichier).verify()        # on vérifie que c'est bien une image lisible
            except Exception:
                messagebox.showwarning("Photos", "Un des fichiers n'est pas une image lisible.",
                                       parent=self)
                return
        self.photos = list(fichiers)
        if self.photos:
            self.info_photos.config(text=f"{len(self.photos)} photo(s) choisie(s)")
        else:
            self.info_photos.config(text="Aucune photo")

    def publier(self):
        texte = self.texte.get().strip()
        if texte == "":
            messagebox.showwarning("Commentaire", "Écrivez un commentaire.", parent=self)
            return
        if len(texte) > 300:
            messagebox.showwarning("Commentaire", "Le commentaire est trop long "
                                   "(300 caractères maximum).", parent=self)
            return
        ajouter_commentaire(self.animal, texte, self.photos)
        self.texte.delete(0, "end")
        self.photos = []
        self.info_photos.config(text="Aucune photo")
        self.afficher_liste()

    def afficher_liste(self):
        for widget in self.liste.winfo_children():
            widget.destroy()
        self.images = []

        tous = commentaires(self.animal)
        self.titre_liste.config(text=f"{len(tous)} commentaire(s)")
        for l in tous:
            c = carte_commentaire(self.liste, l, self.images)
            c.pack(fill="x", pady=5)
            bouton = Bouton(c, f"♥ J'aime ({l['likes']})", lambda: None, couleur=VERT_PALE,
                            police=PETIT_GRAS)
            # le bouton a besoin de lui-même pour changer son texte : on lie le clic après coup
            bouton.bind("<Button-1>", lambda e, l=l, b=bouton: self.aimer(l, b))
            bouton.pack(anchor="w", pady=(8, 0))

    def aimer(self, commentaire, bouton):
        if commentaire["id"] in self.deja_aime:
            return
        self.deja_aime.append(commentaire["id"])
        nombre = aimer_commentaire(commentaire["id"])
        bouton.config(text=f"♥ J'aime ({nombre})")
