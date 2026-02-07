package com.example.gestion_commandes.projections;

import com.example.gestion_commandes.entities.Detail;
import org.springframework.data.rest.core.config.Projection;

@Projection(name = "detailProjection", types = { Detail.class })
public interface DetailProjection {

    Long getId();
    double getQtt();

    // projection imbriquée sur produit
    ProduitInfo getProduit();

    // projection imbriquée sur commande
    CommandeInfo getCommande();

    interface ProduitInfo {
        Long getId();
        String getLibelle();
        double getPrix();
    }

    interface CommandeInfo {
        Long getId();
    }
}
