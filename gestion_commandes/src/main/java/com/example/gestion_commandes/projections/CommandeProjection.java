package com.example.gestion_commandes.projections;

import com.example.gestion_commandes.entities.Commande;
import com.example.gestion_commandes.entities.Detail;
import com.example.gestion_commandes.entities.Produit;
import org.springframework.data.rest.core.config.Projection;

import java.time.LocalDateTime;
import java.util.List;

@Projection(name = "commandeProjection", types = { Commande.class })
public interface CommandeProjection {
    Long getIdCommande();
    double getPrix();
    LocalDateTime getDateHeure();
    Commande.Statut getStatut();
    Commande.StatutP getStatutP();
    Long getIdClient();

    List<DetailSummary> getDetails(); // retourne les détails liés (avec produit)
}
