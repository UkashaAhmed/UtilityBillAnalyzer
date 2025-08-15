package com.example.utility_bill_analyzer.service.impl;

import com.example.utility_bill_analyzer.dto.AnalyzeResponseDto;
import com.example.utility_bill_analyzer.dto.BillMetadata;
import com.example.utility_bill_analyzer.dto.BillUploadResponse;
import com.example.utility_bill_analyzer.service.BillProcessingService;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.springframework.core.io.FileSystemResource;
import org.springframework.http.MediaType;
import org.springframework.http.client.MultipartBodyBuilder;
import org.springframework.stereotype.Service;
import org.springframework.web.multipart.MultipartFile;
import org.springframework.web.reactive.function.BodyInserters;
import org.springframework.web.reactive.function.client.WebClient;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Duration;
import java.time.Instant;
import java.util.UUID;

@Service
public class BillProcessingServiceImpl implements BillProcessingService {

    private final WebClient aiWebClient;
    private final ObjectMapper objectMapper;
    private final Path uploadRoot;

    public BillProcessingServiceImpl(WebClient aiWebClient, ObjectMapper objectMapper) {
        this.aiWebClient = aiWebClient;
        this.objectMapper = objectMapper;
        this.uploadRoot = Path.of("./uploads").toAbsolutePath().normalize();
    }

    @Override
    public BillUploadResponse uploadBill(MultipartFile file, BillMetadata metadata) {
        try {
            // 1) Save file locally
            Files.createDirectories(uploadRoot);
            String storedName = System.currentTimeMillis() + "_" + (file.getOriginalFilename() != null ? file.getOriginalFilename() : "bill");
            Path savedPath = uploadRoot.resolve(storedName);
            file.transferTo(savedPath);

            // 2) Build multipart request to AI
            AnalyzeResponseDto analysis = null;
            try {
                MultipartBodyBuilder mb = new MultipartBodyBuilder();
                mb.part("file", new FileSystemResource(savedPath.toFile()))
                        .filename(savedPath.getFileName().toString())
                        .contentType(MediaType.APPLICATION_OCTET_STREAM);

                String metaJson = (metadata != null) ? objectMapper.writeValueAsString(metadata) : "{}";
                // Send metadata as plain text JSON (FastAPI endpoint expects a Form field)
                mb.part("metadata", metaJson).contentType(MediaType.TEXT_PLAIN);

                analysis = aiWebClient.post()
                        .uri("/analyze")
                        .contentType(MediaType.MULTIPART_FORM_DATA)
                        .body(BodyInserters.fromMultipartData(mb.build()))
                        .retrieve()
                        .bodyToMono(AnalyzeResponseDto.class)
                        .timeout(Duration.ofSeconds(30))
                        .block();
            } catch (Exception ex) {
                // If AI is down or fails, we continue with upload success but analysis=null
                System.err.println("AI analyze failed: " + ex.getMessage());
            }

            // 3) Build response
            BillUploadResponse resp = new BillUploadResponse();
            resp.setBillId(UUID.randomUUID().toString());
            resp.setFileName(file.getOriginalFilename());
            resp.setSizeBytes(file.getSize());
            resp.setStoredPath(savedPath.toString());
            resp.setUploadedAt(Instant.now().toString());
            resp.setAnalysis(analysis);
            return resp;

        } catch (IOException ioe) {
            throw new RuntimeException("Failed to save file", ioe);
        }
    }
}
