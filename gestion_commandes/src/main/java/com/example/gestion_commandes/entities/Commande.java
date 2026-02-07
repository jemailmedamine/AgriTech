package com.example.gestion_commandes.entities;

import com.fasterxml.jackson.annotation.JsonIgnore;
import com.fasterxml.jackson.annotation.JsonProperty;
import jakarta.persistence.*;
import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;
import lombok.ToString;

import java.time.LocalDateTime;
import java.util.List;

@Data
@ToString()
@Entity
@NoArgsConstructor
@AllArgsConstructor
@Table(name = "Commandes")
public class Commande {
    public enum Statut {
        ENCOURS, TERMINER
    }

    public enum StatutP {
        PAYEE, NON_PAYEE
    }
    @PrePersist
    public void initDefaults() {
        if (statut == null) {
            statut = Statut.ENCOURS;
        }
        if (statutP == null) {
            statutP = StatutP.NON_PAYEE;
        }}
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    @JsonProperty("idCommande")
    private Long idCommande;
//    @Column(nullable = false)
//    private double qtt;
    @Column(nullable = false)
    @Temporal(TemporalType.TIMESTAMP)
    private LocalDateTime dateHeure;
    @Column(nullable = false)
    private double prix;
    @Enumerated(EnumType.STRING)
    @Column(length = 20, nullable = false, columnDefinition = "varchar(20) default 'ENCOURS'")
    private Statut statut = Statut.ENCOURS;

    @Enumerated(EnumType.STRING)
    @Column(length = 20, nullable = false, columnDefinition = "varchar(20) default 'NON_PAYEE'")
    private StatutP statutP=StatutP.NON_PAYEE;

//    @ManyToOne
//    @JsonIgnore
//    Client client;
    @Column(nullable = false)
    private Long IdClient ;

    @OneToMany(mappedBy = "commande", cascade = CascadeType.ALL, orphanRemoval = true)
    @JsonIgnore
    private List<Detail> details;
}
