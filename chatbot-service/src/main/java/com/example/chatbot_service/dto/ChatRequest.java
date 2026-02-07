package com.example.chatbot_service.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import lombok.Data;

@Data
public class ChatRequest {
    @NotBlank
    private String message;

    @NotNull
    private String disease; // "rouille_noire", "rouille_jaune", "rouille_brun", "septoriose"

   // @NotBlank
   // private String fieldLocation; // optionnel, pour recommandations contextualisées

    public String getMessage() {
        return message;
    }

    public void setMessage(String message) {
        this.message = message;
    }

    public String getDisease() {
        return disease;
    }

    public void setDisease(String disease) {
        this.disease = disease;
    }

//    public String getFieldLocation() {
//        return fieldLocation;
//    }
//
//    public void setFieldLocation(String fieldLocation) {
//        this.fieldLocation = fieldLocation;
//    }
}

