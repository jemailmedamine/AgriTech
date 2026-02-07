package com.example.gestion_commandes.entities;

import com.fasterxml.jackson.annotation.JsonIgnore;
import com.fasterxml.jackson.annotation.JsonProperty;
import jakarta.persistence.*;
import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;
import lombok.ToString;

import java.util.List;
import java.util.Set;

@Data
@ToString()
@Entity
@NoArgsConstructor
@AllArgsConstructor
@Table(name = "Produits")
public class Produit {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    @JsonProperty("idProduit")
    private Long idProduit;

    @Column(nullable = false)
    private double qttEnStock;
    @Column(nullable = false)
    private String libelle;
    @Column(nullable = false)
    private double prix;
    @Column(columnDefinition = "TEXT", nullable = false)
    private String description;
    @Column(nullable = false)
    private int IdStore ;

    @OneToMany(mappedBy = "produit")
    @JsonIgnore
    private List<Detail> details;

}
