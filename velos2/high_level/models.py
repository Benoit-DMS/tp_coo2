# Create your models here.

from django.db import models


class Pays(models.Model):
    nom = models.CharField()
    tva = models.FloatField()
    tarif_electrique = models.FloatField()
    salaire_minimum = models.FloatField()


class Ville(models.Model):
    nom = models.CharField()
    taxe_immobiliere = models.CharField()
    prix_metre_carre = models.FloatField()
    pays = models.ManyToManyField("Pays")


class Lieu(models.Model):
    nom = models.CharField()
    ville = models.ManyToManyField("Ville")
    superficie = models.FloatField()
    quantite_machines = models.ForeignKey("QuantiteMachine", on_delete=models.PROTECT)
    consomation_electrique = models.FloatField()


class QuantiteMachine(models.Model):
    machine = models.ManyToManyField("Machine")
    nombre = models.IntegerField()


class Machine(models.Model):
    nom = models.CharField()
    prix = models.FloatField()
    duree_de_vie = models.FloatField()
    cout_maintenance = models.FloatField()
    superficie = models.FloatField()


class Transport(models.Model):
    nombre_palettes = models.IntegerField()
    cout = models.FloatField()
    delai = models.FloatField()
    depart = models.ManyToManyField("Lieu", related_name="depart+")
    arrive = models.ManyToManyField("Lieu")


class Operation(models.Model):
    nom = models.CharField()
    operation_suivante = models.ForeignKey(
        "self", on_delete=models.PROTECT
    )  # liste chaînée
    cout = models.FloatField()
    machine = models.ManyToManyField("Machine")
    quantite_produit = models.ManyToManyField("QuantiteProduit")
    heure_de_travail = models.FloatField()
    consommation_electrique = models.FloatField()


class Produit(models.Model):
    nom = models.CharField()
    prix_de_vente = models.FloatField()
    duree_de_vie = models.FloatField()
    nombre_par_palette = models.IntegerField()
    operations = models.ManyToManyField("Operation")


class PrixProduit(models.Model):
    produit = models.ManyToManyField("Produit")
    prix_achat = models.FloatField()


class Fournisseur(models.Model):
    nom = models.CharField()
    produit = models.ManyToManyField("Produit")
    prix_produits = models.ForeignKey("PrixProduit", on_delete=models.PROTECT)


class QuantiteProduit(models.Model):
    produit = models.ManyToManyField("Produit")
    nombre = models.IntegerField()


class Stock(models.Model):
    quantite_produits = models.ForeignKey("QuantiteProduit", on_delete=models.PROTECT)
    palettes_max = models.IntegerField()


class PointDeVente(models.Model):
    nom = models.CharField()
    lieu = models.ManyToManyField("Lieu")
    heures_de_travail = models.FloatField()
    stock = models.ManyToManyField("Stock")


class Facture(models.Model):
    quantite_produits = models.ForeignKey("QuantiteProduit", on_delete=models.PROTECT)
    reduction = models.FloatField()
    Point_de_vente = models.ManyToManyField("PointDeVente")
    client = models.CharField()
