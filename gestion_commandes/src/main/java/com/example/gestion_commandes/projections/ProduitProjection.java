package com.example.gestion_commandes.projections;



import com.example.gestion_commandes.entities.Produit;
import org.springframework.data.rest.core.config.Projection;

@Projection(name = "produitProjection", types = { Produit.class })
public interface ProduitProjection {
    Long getIdProduit();
    String getLibelle();
    double getPrix();
    double getQttEnStock();
    String getDescription();
    Long getIdStore();
}
