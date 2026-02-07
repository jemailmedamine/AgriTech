package com.example.chatbot_service.service;

import org.springframework.stereotype.Service;
import org.springframework.web.reactive.function.client.WebClient;
import reactor.core.publisher.Mono;

import java.util.List;
import java.util.Map;

@Service
public class ChatService {

    private final WebClient webClient;

    public ChatService(WebClient webClient) {
        this.webClient = webClient;
    }

    public String chat(String message, String disease) {  // ← fieldLocation enlevé
        String prompt = String.format(
                "Vous êtes un expert en agriculture spécialisé sur le blé. "
                        + "Le champ présente la maladie %s. "
                        + "Le propriétaire demande des recommandations pratiques pour limiter les dégâts. "
                        + "Répondez de façon claire, concise et adaptée au contexte tunisien quand c'est pertinent : %s",
                disease, message
        );

        // Ou mieux : version avec message system + user (plus efficace avec les modèles instruct)
        List<Map<String, Object>> messages = List.of(
                Map.of("role", "system", "content",
                        "Vous êtes un expert agricole tunisien spécialisé dans les maladies du blé. "
                                + "Donnez des conseils pratiques, réalistes et adaptés au climat méditerranéen / tunisien. "
                                + "Soyez clair, concis, et structurez vos réponses avec des listes numérotées quand c'est utile."),
                Map.of("role", "user", "content",
                        String.format("Maladie observée : %s\nQuestion / observation : %s", disease, message))
        );

        return webClient.post()
                .uri("/chat/completions")
                .bodyValue(Map.of(
                        "model", "meta-llama/llama-4-scout-17b-16e-instruct",
                        "messages", messages,
                        "temperature", 0.65,      // un peu plus déterministe
                        "max_tokens", 2000
                ))
                .retrieve()
                .bodyToMono(Map.class)
                .map(response -> {
                    @SuppressWarnings("unchecked")
                    List<Map<String, Object>> choices = (List<Map<String, Object>>) response.get("choices");
                    if (choices == null || choices.isEmpty()) {
                        return "Désolé, impossible de générer une réponse pour le moment.";
                    }
                    @SuppressWarnings("unchecked")
                    Map<String, Object> msg = (Map<String, Object>) choices.get(0).get("message");
                    String content = (String) msg.get("content");
                    return content != null ? content.trim() : "Réponse vide.";
                })
                .block();
    }
}