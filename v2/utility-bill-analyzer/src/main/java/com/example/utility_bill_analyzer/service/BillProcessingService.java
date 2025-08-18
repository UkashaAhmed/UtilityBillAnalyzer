package com.example.utility_bill_analyzer.service;



import com.example.utility_bill_analyzer.dto.BillMetadata;
import com.example.utility_bill_analyzer.dto.BillUploadResponse;
import org.springframework.web.multipart.MultipartFile;

public interface BillProcessingService {
    BillUploadResponse uploadBill(MultipartFile file, BillMetadata metadata);
}
