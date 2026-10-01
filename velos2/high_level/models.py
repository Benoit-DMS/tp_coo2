# Create your models here.

# pour le TP 3, : import json
# json.dumps(dict)

from django.db import models


class Pays(models.Model):
    nom = models.CharField()
    tva = models.FloatField()
    tarif_electrique = models.FloatField()
    salaire_minimum = models.FloatField()

    def __str__(self):
        return self.nom


class Ville(models.Model):
    nom = models.CharField()
    taxe_immobiliere = models.CharField()
    prix_metre_carre = models.FloatField()
    pays = models.ManyToManyField("Pays")

    def __str__(self):
        return self.nom


class Lieu(models.Model):
    nom = models.CharField()
    ville = models.ManyToManyField("Ville")
    superficie = models.FloatField()
    quantite_machine = models.ForeignKey("QuantiteMachine", on_delete=models.PROTECT)
    consommation_electrique = models.FloatField()
    # ajouter un stock

    def __str__(self):
        return self.nom

    def costs(self):
        s_lieu = 0
        +self.ville.prix_metre_carre * self.superficie
        +self.consommation_electrique * self.ville.pays.tarif_electrique
        return s_lieu


class QuantiteMachine(models.Model):
    machine = models.ManyToManyField("Machine")
    nombre = models.IntegerField()


class Machine(models.Model):
    nom = models.CharField()
    prix = models.FloatField()
    duree_de_vie = models.FloatField()
    cout_maintenance = models.FloatField()
    superficie = models.FloatField()

    def __str__(self):
        return self.nom

    def costs(self):
        s_mac = 0
        +self.prix * self.machine.quantite_machine.nombre
        return s_mac


class Transport(models.Model):
    nom = models.CharField()
    nombre_palettes = models.IntegerField()
    cout = models.FloatField()
    delai = models.FloatField()
    depart = models.ManyToManyField("Lieu", related_name="depart+")
    arrive = models.ManyToManyField("Lieu")

    def __str__(self):
        return self.nom

    def costs(self):
        s_tr = 0
        #      + self.cout
        return s_tr


class Operation(models.Model):
    nom = models.CharField()
    operation_suivante = models.ForeignKey("self", on_delete=models.PROTECT)
    cout = models.FloatField()
    machine = models.ManyToManyField("Machine")
    quantite_produit = models.ManyToManyField("QuantiteProduit")
    heures_de_travail = models.FloatField()
    consommation_electrique = models.FloatField()

    def __str__(self):
        return self.nom

    def costs(self):
        s_op = 0
        #       + self.cout
        +self.consommation_electrique * self.machine.quantite_machine_set.first().lieu_set.first().ville.pays.tarif_electrique
        +self.heures_de_travail * self.machine.quantite_machine_set.first().lieu_set.first().ville.pays.salaire_minimum
        return s_op


class Produit(models.Model):
    nom = models.CharField()
    prix_de_vente = models.FloatField()
    duree_de_vie = models.FloatField()
    nombre_par_palette = models.IntegerField()
    operation = models.ManyToManyField("Operation")

    def __str__(self):
        return self.nom

    def costs(self):
        s_prod = 0
        operation = self.operation
        while operation.operation_suivante:
            s_prod = s_prod + operation.costs
            operation = operation.operation_suivante
        return s_prod


class PrixProduit(models.Model):
    produit = models.ManyToManyField("Produit")
    prix_achat = models.FloatField()


class Fournisseur(models.Model):
    nom = models.CharField()
    produit = models.ManyToManyField("Produit")
    prix_produits = models.ForeignKey("PrixProduit", on_delete=models.PROTECT)

    def __str__(self):
        return self.nom


class QuantiteProduit(models.Model):
    produit = models.ManyToManyField("Produit")
    nombre = models.IntegerField()

    def costs(self):
        s_qp = 0
        +self.produit.costs() * self.nombre
        return s_qp


class Stock(models.Model):
    quantite_produits = models.ForeignKey("QuantiteProduit", on_delete=models.PROTECT)
    palettes_max = models.IntegerField()

    def costs(self):
        s_stock = 0
        return s_stock


class PointDeVente(models.Model):
    nom = models.CharField()
    lieu = models.ManyToManyField("Lieu")
    heures_de_travail = models.FloatField()
    stock = models.ManyToManyField("Stock")

    def costs(self):
        s_pdv = 0
        #        + self.costs
        +self.heures_de_travail * self.machine.quantite_machine_set.first().lieu_set.first().ville.pays.salaire_minimum
        return s_pdv


class Facture(models.Model):
    quantite_produits = models.ForeignKey("QuantiteProduit", on_delete=models.PROTECT)
    reduction = models.FloatField()
    Point_de_vente = models.ManyToManyField("PointDeVente")
    client = models.CharField()
