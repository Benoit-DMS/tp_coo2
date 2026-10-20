# Create your models here.

# pour le TP 3, : import json
# json.dumps(dict)

from django.db import models


class Pays(models.Model):
    nom = models.CharField(max_length=100)
    tva = models.FloatField()
    tarif_electrique = models.FloatField()
    salaire_minimum = models.FloatField()

    def __str__(self):
        return self.nom

    def json(self):
        return{
            "nom": self.nom,
            "tva": self.tva,
            "tarif_electrique": self.tarif_electrique,
            "salaire_minimum": self.salaire_minimum,
        }


class Ville(models.Model):
    nom = models.CharField(max_length=100)
    taxe_immobiliere = models.FloatField()
    prix_m2 = models.FloatField()
    pays = models.ForeignKey("Pays", on_delete=models.PROTECT, blank=True, null=True)

    def __str__(self):
        return self.nom

    def json(self):
        return{
            "nom": self.nom,
            "taxe_immobiliere": self.taxe_immobiliere,
            "prix_m2": self.prix_m2,
            "pays": self.pays,
        }


class Lieu(models.Model):
    nom = models.CharField(max_length=100)
    ville = models.ForeignKey("Ville", on_delete=models.PROTECT, blank=True, null=True)
    superficie = models.FloatField()
    quantite_machine = models.ManyToManyField("QuantiteMachine", blank=True, null=True)
    consommation_electrique = models.FloatField()
    # ajouter un stock

    def __str__(self):
        return self.nom

    def costs(self):
        return(
        self.ville.prix_m2 * self.superficie
        +self.consommation_electrique * self.ville.pays.tarif_electrique
        )

    def json(self):
        return{
            "nom": self.nom,
            "ville": self.ville,
            "superficie": self.superficie,
            "quantite_machine": self.quantite_machine,
            "consommation_electrique": self.consommation_electrique,
        }


class QuantiteMachine(models.Model):
    machine = models.ForeignKey("Machine", blank=True, null=True, on_delete=models.PROTECT)
    nombre = models.IntegerField()

    #def __str__(self):
            #return self.machine

    def json(self):
        return{
            "machine": self.machine,
            "nombre": self.nombre,
        }


class Machine(models.Model):
    nom = models.CharField(max_length=100)
    prix = models.FloatField()
    duree_de_vie = models.FloatField()
    cout_maintenance = models.FloatField()
    superficie = models.FloatField()

    def __str__(self):
        return self.nom

    def costs(self):
        return(
        self.prix * self.machine.quantite_machine.nombre
        )

    def json(self):
        return{
            "nom":self.nom,
            "prix":self.prix,
            "duree_de_vie":self.duree_de_vie,
            "cout_maintenance":self.cout_maintenance,
            "superficie":self.superficie,
        }


class Transport(models.Model):
    nom = models.CharField(max_length=100, blank=True, null=True)
    nombre_palettes = models.IntegerField()
    cout = models.FloatField()
    delai = models.FloatField()
    depart = models.ForeignKey("Lieu", on_delete=models.PROTECT, related_name="depart+", blank=True, null=True)
    arrivee = models.ForeignKey("Lieu", on_delete=models.PROTECT, blank=True, null=True)

    def __str__(self):
        return self.nom

    def costs(self):
        return(
            self.cout
        )

    def json(self):
        return{
            "nom":self.nom,
            "nombre_palettes":self.nombre_palettes,
            "cout":self.cout,
            "delai":self.delai,
            "depart":self.depart,
            "arrivee":self.arrivee,
        }


class Operation(models.Model):
    nom = models.CharField(max_length=100)
    operation_suivante = models.ForeignKey("self",blank=True, null=True, on_delete=models.PROTECT)
    cout = models.FloatField()
    machine = models.ForeignKey("Machine", on_delete=models.PROTECT, blank=True, null=True)
    quantite_produit = models.ManyToManyField("QuantiteProduit")
    heures_de_travail = models.FloatField()
    consommation_electrique = models.FloatField()

    def __str__(self):
        return self.nom

    def costs(self):
        return (
        + self.cout
        +self.consommation_electrique * self.machine.quantite_machine_set.first().lieu_set.first().ville.pays.tarif_electrique
        +self.heures_de_travail * self.machine.quantite_machine_set.first().lieu_set.first().ville.pays.salaire_minimum
        )

    def json(self):
        return{
            "nom": self.nom,
            "operation_suivante": self.operation_suivante,
            "cout": self.cout,
            "machine": self.machine,
            "quantite_produit": self.quantite_produit,
            "heures_de_travail": self.heures_de_travail,
            "consommation_electrique": self.consommation_electrique,
        }


class Produit(models.Model):
    nom = models.CharField(max_length=100)
    prix_de_vente = models.FloatField()
    duree_de_vie = models.FloatField()
    nombre_par_palette = models.IntegerField()
    operation = models.ForeignKey("Operation", blank=True, null=True, on_delete=models.PROTECT)

    def __str__(self):
        return self.nom

    def costs(self):
        s_prod = 0
        operation = self.operation
        while operation.operation_suivante:
            s_prod = s_prod + operation.costs
            operation = operation.operation_suivante
        return s_prod

    def json(self):
        return{
            "nom":self.nom,
            "prix_de_vente":self.prix_de_vente,
            "duree_de_vie":self.duree_de_vie,
            "nombre_par_palette":self.nombre_par_palette,
            "operation":self.operation,
        }


class PrixProduit(models.Model):
    produit = models.ForeignKey("Produit", on_delete=models.PROTECT, blank=True, null=True)
    prix_achat = models.FloatField()

    def json(self):
        return{
            "produit":self.produit,
            "prix_achat":self.prix_achat,
        }


class Fournisseur(models.Model):
    nom = models.CharField(max_length=100)
    #produit = models.ManyToManyField("Produit")
    prix_produits = models.ManyToManyField("PrixProduit")

    def __str__(self):
        return self.nom

    def json(self):
        return{
            "nom":self.nom,
            #"produit":self.produit,
            "prix_produits":self.prix_produits,
        }


class QuantiteProduit(models.Model):
    produit = models.ForeignKey("Produit", on_delete=models.PROTECT, blank=True, null=True)
    nombre = models.IntegerField()

    def costs(self):
        return(
        self.produit.costs() * self.nombre
        )

    def json(self):
        return{
            "produit":self.produit,
            "nombre":self.nombre,
        }


class Stock(models.Model):
    quantite_produits = models.ForeignKey("QuantiteProduit", on_delete=models.PROTECT)
    palettes_max = models.IntegerField()

    def costs(self):
        return(
            self.cout
        )

    def json(self):
        return{
            "quantite_produits":self.quantite_produits,
            "palettes_max":self.palettes_max,
        }


class PointDeVente(models.Model):
    nom = models.CharField(max_length=100)
    lieu = models.ForeignKey("Lieu", on_delete=models.PROTECT, blank=True, null=True)
    heures_de_travail = models.FloatField()
    stock = models.ForeignKey("Stock", on_delete=models.PROTECT, blank=True, null=True)

    def __str__(self):
        return self.nom

    #def costs(self):
        #return(
        #        + self.costs
        #self.heures_de_travail * self.machine.quantite_machine_set.first().lieu_set.first().ville.pays.salaire_minimum
        #)

    def json(self):
        return{
            "nom":self.nom,
            "lieu":self.lieu,
            "heures_de_travail":self.heures_de_travail,
            "stock":self.stock,
        }


class Facture(models.Model):
    quantite_produits = models.ManyToManyField("QuantiteProduit")
    reduction = models.FloatField()
    point_de_vente = models.ForeignKey("PointDeVente", on_delete=models.PROTECT, blank=True, null=True)
    client = models.CharField(max_length=100)

    def __str__(self):
        return self.client

    def json(self):
        return{
            "quantite_produits":self.quantite_produits,
            "reduction":self.reduction,
            "point_de_vente":self.point_de_vente,
            "client":self.client,
        }
