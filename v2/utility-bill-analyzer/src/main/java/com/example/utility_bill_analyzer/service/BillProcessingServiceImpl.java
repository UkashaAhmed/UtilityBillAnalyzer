package com.example.utility_bill_analyzer.service.impl;

import com.example.utility_bill_analyzer.dto.AnalyzeResponseDto;
import com.example.utility_bill_analyzer.dto.BillMetadata;
import com.example.utility_bill_analyzer.dto.BillUploadResponse;
import com.example.utility_bill_analyzer.service.BillProcessingService;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.core.io.FileSystemResource;
import org.springframework.http.MediaType;
import org.springframework.http.client.MultipartBodyBuilder;
import org.springframework.stereotype.Service;
import org.springframework.web.multipart.MultipartFile;
import org.springframework.web.reactive.function.BodyInserters;
import org.springframework.web.reactive.function.client.WebClient;
import reactor.core.publisher.Mono;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Duration;
import java.time.Instant;
import java.util.UUID;

@Service
public class BillProcessingServiceImpl implements BillProcessingService {

    private final WebClient basicAiClient;
    private final WebClient advancedAiClient;
    private final ObjectMapper objectMapper;
    private final Path uploadRoot;

    public BillProcessingServiceImpl(
            @Qualifier("basicAiClient") WebClient basicAiClient,
            @Qualifier("advancedAiClient") WebClient advancedAiClient,
            ObjectMapper objectMapper
    ) {
        this.basicAiClient = basicAiClient;
        this.advancedAiClient = advancedAiClient;
        this.objectMapper = objectMapper;
        this.uploadRoot = Path.of("./uploads").toAbsolutePath().normalize();
    }

    @Override
    public BillUploadResponse uploadBill(MultipartFile file, BillMetadata metadata) {
        try {
            // 1) Persist the uploaded file
            Files.createDirectories(uploadRoot);
            String original = (file.getOriginalFilename() != null) ? file.getOriginalFilename() : "bill";
            String storedName = System.currentTimeMillis() + "_" + original;
            Path savedPath = uploadRoot.resolve(storedName);
            file.transferTo(savedPath);

            // 2) Choose AI service based on frontend selection (metadata.analysisMode)
            String mode = (metadata != null && metadata.getAnalysisMode() != null)
                    ? metadata.getAnalysisMode()
                    : "basic";
            boolean isAdvanced = "advanced".equalsIgnoreCase(mode);

            WebClient client = isAdvanced ? advancedAiClient : basicAiClient;
            String aiUri = "/analyze"; // both services expose /analyze

            // 3) Build multipart form-data
            MultipartBodyBuilder mb = new MultipartBodyBuilder();
            mb.part("file", new FileSystemResource(savedPath.toFile()))
                    .filename(savedPath.getFileName().toString())
                    .contentType(MediaType.APPLICATION_OCTET_STREAM);

            String metaJson = (metadata != null) ? objectMapper.writeValueAsString(metadata) : "{}";
            mb.part("metadata", metaJson).contentType(MediaType.TEXT_PLAIN);

            // 4) Call the selected AI service; log error body on failure
            AnalyzeResponseDto analysis = null;
            try {
                analysis = client.post()
                        .uri(aiUri)
                        .contentType(MediaType.MULTIPART_FORM_DATA)
                        .body(BodyInserters.fromMultipartData(mb.build()))
                        .exchangeToMono(resp -> {
                            if (resp.statusCode().isError()) {
                                return resp.bodyToMono(String.class).flatMap(body ->
                                        Mono.error(new RuntimeException("AI (" + mode + ") " + resp.statusCode() + " body: " + body)));
                            }
                            return resp.bodyToMono(AnalyzeResponseDto.class);
                        })
                        .timeout(Duration.ofSeconds(30))
                        .block();
            } catch (Exception ex) {
                System.err.println("AI analyze failed (" + mode + "): " + ex.getMessage());
                // Optional fallback: if advanced fails, try basic
                if (isAdvanced) {
                    try {
                        analysis = basicAiClient.post()
                                .uri("/analyze")
                                .contentType(MediaType.MULTIPART_FORM_DATA)
                                .body(BodyInserters.fromMultipartData(mb.build()))
                                .exchangeToMono(resp -> {
                                    if (resp.statusCode().isError()) {
                                        return resp.bodyToMono(String.class).flatMap(body ->
                                                Mono.error(new RuntimeException("AI (fallback basic) " + resp.statusCode() + " body: " + body)));
                                    }
                                    return resp.bodyToMono(AnalyzeResponseDto.class);
                                })
                                .timeout(Duration.ofSeconds(30))
                                .block();
                    } catch (Exception ignored) {
                        System.err.println("AI fallback (basic) also failed: " + ignored.getMessage());
                    }
                }
            }

            // 5) Build and return the API response
            BillUploadResponse resp = new BillUploadResponse();
            resp.setBillId(UUID.randomUUID().toString());
            resp.setFileName(original);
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
