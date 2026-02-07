package com.example.chatbot_service.controller;

import com.example.chatbot_service.dto.ChatRequest;
import com.example.chatbot_service.dto.ChatResponse;
import com.example.chatbot_service.service.ChatService;
import jakarta.validation.Valid;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/chat")
public class ChatController {

    private final ChatService chatService;

    public ChatController(ChatService chatService) {
        this.chatService = chatService;
    }

    @PostMapping
    public ChatResponse chat(@Valid @RequestBody ChatRequest request) {
        String reply = chatService.chat(
                request.getMessage(),
                request.getDisease()
               // request.getFieldLocation()
        );
        return new ChatResponse(reply);
    }
}
