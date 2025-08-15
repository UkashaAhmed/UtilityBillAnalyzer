package com.example.utility_bill_analyzer.storage;

import com.example.utility_bill_analyzer.config.StorageProperties;
import org.springframework.stereotype.Component;
import org.springframework.util.StringUtils;
import org.springframework.web.multipart.MultipartFile;

import java.io.IOException;
import java.nio.file.*;
import java.time.LocalDate;
import java.util.UUID;

@Component
public class FileStorage {
    private final StorageProperties properties;

    public FileStorage(StorageProperties properties) {
        this.properties = properties;
    }

    public StoredFile store(MultipartFile file) throws IOException {
        String cleanName = StringUtils.cleanPath(file.getOriginalFilename() == null ? "file" : file.getOriginalFilename());
        String ext = "";
        int dot = cleanName.lastIndexOf('.');
        if (dot > 0) ext = cleanName.substring(dot);

        String billId = UUID.randomUUID().toString();
        String storedName = billId + ext.toLowerCase();

        Path base = Paths.get(properties.getUploadDir()).toAbsolutePath().normalize();
        Path dated = base.resolve(LocalDate.now().toString());
        Files.createDirectories(dated);

        Path destination = dated.resolve(storedName);
        Files.copy(file.getInputStream(), destination, StandardCopyOption.REPLACE_EXISTING);

        return new StoredFile(billId, cleanName, storedName, destination.toString());
    }

    public record StoredFile(String billId, String originalName, String storedName, String absolutePath) {}
}