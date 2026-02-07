package com.example.gestion_commandes.repository;

import com.example.gestion_commandes.entities.Commande;
import com.example.gestion_commandes.projections.CommandeProjection;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.rest.core.annotation.RepositoryRestResource;

@RepositoryRestResource(path = "commandes", excerptProjection = CommandeProjection.class)
public interface CommandeRepository extends JpaRepository<Commande,Long > {
}
