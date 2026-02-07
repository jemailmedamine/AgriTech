package com.example.gestion_commandes.entities;

import com.fasterxml.jackson.annotation.JsonIgnore;
import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import jakarta.persistence.*;
import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

@Data
@Entity
@NoArgsConstructor
@AllArgsConstructor
@Table(name = "detail")
public class Detail {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    // 🔵 TABLE MÈRE
    @ManyToOne
    @JoinColumn(name = "commande_id", nullable = false)
    @JsonIgnoreProperties({"details"})
    private Commande commande;

    // 🔵 PRODUIT
    @ManyToOne
    @JoinColumn(name = "produit_id", nullable = false)
    @JsonIgnoreProperties({"details"})
    private Produit produit;

    // 🔴 CHAMP SUPPLÉMENTAIRE
    @Column(nullable = false)
    private double qtt;
}
