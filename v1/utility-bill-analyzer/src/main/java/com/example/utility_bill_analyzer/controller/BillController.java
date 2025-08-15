package com.example.utility_bill_analyzer.controller;

import com.example.utility_bill_analyzer.dto.BillMetadata;
import com.example.utility_bill_analyzer.dto.BillUploadResponse;
import com.example.utility_bill_analyzer.service.BillProcessingService;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.springframework.http.MediaType;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestPart;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.multipart.MultipartFile;

@RestController
@RequestMapping("/api/bills")
public class BillController {

    private final BillProcessingService service;
    private final ObjectMapper objectMapper;

    public BillController(BillProcessingService service, ObjectMapper objectMapper) {
        this.service = service;
        this.objectMapper = objectMapper;
    }

    @PostMapping(value = "/upload", consumes = MediaType.MULTIPART_FORM_DATA_VALUE)
    public BillUploadResponse upload(
            @RequestPart("file") MultipartFile file,
            @RequestPart(value = "metadata", required = false) String metadataJson
    ) {
        BillMetadata metadata = null;
        try {
            if (metadataJson != null && !metadataJson.isBlank()) {
                metadata = objectMapper.readValue(metadataJson, BillMetadata.class);
            }
        } catch (Exception e) {
            // Optional: wrap in a 400
            throw new IllegalArgumentException("Invalid metadata JSON: " + e.getMessage(), e);
        }
        return service.uploadBill(file, metadata);
    }
}
