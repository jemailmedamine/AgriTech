package com.example.proxy.route_config;

import org.springframework.cloud.gateway.route.RouteLocator;
import org.springframework.cloud.gateway.route.builder.RouteLocatorBuilder;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

import org.springframework.cloud.gateway.route.RouteLocator;
import org.springframework.cloud.gateway.route.builder.RouteLocatorBuilder;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

@Configuration
public class GatewayConfig {

    @Bean
    public RouteLocator customRouteLocator(RouteLocatorBuilder builder) {
        return builder.routes()
                // Route 1 :
                .route("gestion_commandes_route", r -> r
                        .path("/gestion_commandes/**")          // tu peux garder ce préfixe pour l'URL cliente
                        .filters(f -> f.stripPrefix(1))
                        .uri("lb://GESTION-COMMANDES"))         // nom exact tel qu'enregistré dans Eureka (majuscules + tirets)
                // Route 2 :
                .route("gestion_admin_route", r -> r
                        .path("/gestion_admin/**")          // tu peux garder ce préfixe pour l'URL cliente
                        .filters(f -> f.stripPrefix(1))
                        .uri("lb://GESTION-ADMIN"))         // nom exact tel qu'enregistré dans Eureka (majuscules + tirets)
                // Route 3 : Maladie Resultat (Node.js)
                .route("maladie_resultat_route", r -> r
                        .path("/maladie_resultat/**")
                        .filters(f -> f
                                .stripPrefix(1)
                                .preserveHostHeader())  // ← Ajout crucial pour Node.js/Express
                        .uri("lb://MALADIE-RESULTAT"))       // nom exact tel qu'enregistré dans Eureka (majuscules + tirets)
                // Route 4 :
                .route("gestion_owners_route", r -> r
                        .path("/gestion_owners/**")          // tu peux garder ce préfixe pour l'URL cliente
                        .filters(f -> f.stripPrefix(1))
                        .uri("lb://GESTION-OWNERS"))
                // Route 5 :
                .route("chatbot_service_route", r -> r
                        .path("/chatbot_service/**")          // tu peux garder ce préfixe pour l'URL cliente
                        .filters(f -> f.stripPrefix(1))
                        .uri("lb://CHATBOT-SERVICE"))

                .build();
    }
}
