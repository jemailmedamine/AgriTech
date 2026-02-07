package com.example.gestion_commandes.repository;

import com.example.gestion_commandes.entities.Produit;
import com.example.gestion_commandes.projections.ProduitProjection;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.rest.core.annotation.RepositoryRestResource;


@RepositoryRestResource(excerptProjection = ProduitProjection.class)
public interface ProduitRepository extends JpaRepository<Produit,Long > {
}
