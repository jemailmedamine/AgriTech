package com.example.gestion_commandes.projections;

import com.example.gestion_commandes.entities.Detail;
import org.springframework.data.rest.core.config.Projection;

@Projection(name = "detailSummary", types = { Detail.class })
public interface DetailSummary {

    Long getId();

    double getQtt();

    ProduitInfo getProduit();  // Réutilise ton interface existante

    interface ProduitInfo {
        Long getIdProduit();
        String getLibelle();
        double getPrix();
    }
}
