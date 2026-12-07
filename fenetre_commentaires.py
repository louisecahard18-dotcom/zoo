import tkinter as tk
from tkinter import filedialog, messagebox

from donnees import commentaires, ajouter_commentaire, aimer_commentaire
from style import (BEIGE, CREME, NOIR, VERT_CLAIR, VERT_PALE, BEIGE_FONCE,
                   SOUS_TITRE, GRAS, PETIT, PETIT_GRAS,
                   Bouton, carte, champ_texte, zone_defilante, mettre_a_jour_defilement,
                   carte_commentaire)


class FenetreCommentaires(tk.Frame):

    def __init__(self, app, animal):
        super().__init__(app, bg=BEIGE)
        self.app = app
        self.animal = animal
        self.photos = []        # les photos choisies pour le prochain commentaire
        self.images = []        # les photos affichées (il faut les garder en mémoire)
        self.deja_aime = []     # les commentaires déjà aimés pendant cette visite

        entete = tk.Frame(self, bg=VERT_PALE)
        entete.pack(fill="x")
        tk.Frame(entete, bg=VERT_CLAIR, height=8).pack(fill="x")
        ligne = tk.Frame(entete, bg=VERT_PALE)
        ligne.pack(fill="x", padx=20, pady=10)
        Bouton(ligne, "Retour à la fiche", lambda: app.afficher_fiche(animal),
               couleur=BEIGE_FONCE).pack(side="left")
        tk.Label(ligne, text=f"Photos et commentaires sur {animal.nom}", font=SOUS_TITRE,
                 bg=VERT_PALE, fg=NOIR).pack(side="left", padx=20)

        # le formulaire
        formulaire = carte(self, padx=20, pady=14)
        formulaire.pack(fill="x", padx=20, pady=(14, 8))
        tk.Label(formulaire, text="Votre commentaire (300 caractères maximum)", font=GRAS,
                 bg=CREME, fg=NOIR).pack(anchor="w")
        self.texte = champ_texte(formulaire, largeur=100)
        self.texte.pack(anchor="w", pady=(4, 10))

        ligne_photos = tk.Frame(formulaire, bg=CREME)
        ligne_photos.pack(fill="x")
        Bouton(ligne_photos, "Ajouter des photos (3 PNG maximum)", self.choisir_photos,
               couleur=BEIGE_FONCE).pack(side="left")
        self.info_photos = tk.Label(ligne_photos, text="Aucune photo", font=PETIT, bg=CREME,
                                    fg=NOIR)
        self.info_photos.pack(side="left", padx=12)
        Bouton(ligne_photos, "Publier", self.publier).pack(side="right")

        # la liste des commentaires
        self.titre_liste = tk.Label(self, font=GRAS, bg=BEIGE, fg=NOIR)
        self.titre_liste.pack(anchor="w", padx=22, pady=(6, 0))
        conteneur = tk.Frame(self, bg=BEIGE)
        conteneur.pack(fill="both", expand=True, padx=20, pady=(4, 12))
        self.cadre, self.canvas = zone_defilante(conteneur)
        self.afficher_liste()

    def choisir_photos(self):
        fichiers = filedialog.askopenfilenames(parent=self, title="Choisir 3 photos PNG au maximum",
                                               filetypes=[("Images PNG", "*.png")])
        if len(fichiers) > 3:
            messagebox.showwarning("Photos", "Vous pouvez mettre 3 photos au maximum.",
                                   parent=self)
            return
        for fichier in fichiers:
            try:
                tk.PhotoImage(file=fichier)         # on vérifie que c'est bien un PNG lisible
            except tk.TclError:
                messagebox.showwarning("Photos", "Une des images n'est pas un PNG valide.",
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
        for widget in self.cadre.winfo_children():
            widget.destroy()
        self.images = []

        liste = commentaires(self.animal)
        self.titre_liste.config(text=f"{len(liste)} commentaire(s)")
        for i, l in enumerate(liste):
            c = carte_commentaire(self.cadre, l, self.images)
            c.grid(row=i, column=0, sticky="w", padx=4, pady=5)
            bouton = Bouton(c, f"♥ J'aime ({l['likes']})", lambda: None, couleur=VERT_PALE,
                            police=PETIT_GRAS)
            # le bouton a besoin de lui-même pour changer son texte : on lie le clic après coup
            bouton.bind("<Button-1>", lambda e, l=l, b=bouton: self.aimer(l, b))
            bouton.pack(anchor="w", pady=(8, 0))
        mettre_a_jour_defilement(self.cadre, self.canvas)

    def aimer(self, commentaire, bouton):
        if commentaire["id"] in self.deja_aime:
            return
        self.deja_aime.append(commentaire["id"])
        nombre = aimer_commentaire(commentaire["id"])
        bouton.config(text=f"♥ J'aime ({nombre})")
