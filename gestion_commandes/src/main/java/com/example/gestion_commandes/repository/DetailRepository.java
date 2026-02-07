package com.example.gestion_commandes.repository;

import com.example.gestion_commandes.entities.Detail;
import com.example.gestion_commandes.projections.DetailProjection;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.rest.core.annotation.RepositoryRestResource;

@RepositoryRestResource(excerptProjection = DetailProjection.class)
public interface DetailRepository extends JpaRepository<Detail, Long> {
}
