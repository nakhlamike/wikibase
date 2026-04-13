import Foundation
import SwiftUI
import UniformTypeIdentifiers

@Observable
@MainActor
final class DocumentsViewModel {
    let apiClient: APIClient
    let tenantId: String

    var documents: [Document] = []
    var selectedDocument: Document?
    var isLoading = false
    var isUploading = false
    var uploadProgress: Double = 0
    var ingestJob: Job?
    var error: String?
    var sortOrder: SortOrder = .dateDesc
    var filterStatus: DocumentStatus?

    enum SortOrder: String, CaseIterable {
        case dateDesc = "Newest First"
        case dateAsc = "Oldest First"
        case nameAsc = "Name A-Z"
        case nameDesc = "Name Z-A"
        case sizeDesc = "Largest First"
        case sizeAsc = "Smallest First"
    }

    var sortedDocuments: [Document] {
        var filtered = documents
        if let filterStatus {
            filtered = filtered.filter { $0.status == filterStatus }
        }

        switch sortOrder {
        case .dateDesc: return filtered.sorted { $0.createdAt > $1.createdAt }
        case .dateAsc: return filtered.sorted { $0.createdAt < $1.createdAt }
        case .nameAsc: return filtered.sorted { $0.originalFilename.localizedCaseInsensitiveCompare($1.originalFilename) == .orderedAscending }
        case .nameDesc: return filtered.sorted { $0.originalFilename.localizedCaseInsensitiveCompare($1.originalFilename) == .orderedDescending }
        case .sizeDesc: return filtered.sorted { $0.size > $1.size }
        case .sizeAsc: return filtered.sorted { $0.size < $1.size }
        }
    }

    init(apiClient: APIClient, tenantId: String) {
        self.apiClient = apiClient
        self.tenantId = tenantId
    }

    func loadDocuments() async {
        isLoading = true
        error = nil
        do {
            let response = try await apiClient.listDocuments(tenantId: tenantId)
            documents = response.items
        } catch {
            self.error = error.localizedDescription
        }
        isLoading = false
    }

    func uploadFile(url: URL) async {
        isUploading = true
        uploadProgress = 0
        error = nil

        do {
            // Simulate upload progress
            uploadProgress = 0.3
            let document = try await apiClient.uploadDocument(tenantId: tenantId, fileURL: url)
            uploadProgress = 1.0
            documents.insert(document, at: 0)

            // Auto-ingest
            try await Task.sleep(for: .milliseconds(500))
            await ingestDocument(document)
        } catch {
            self.error = error.localizedDescription
        }

        isUploading = false
        uploadProgress = 0
    }

    func uploadFiles(urls: [URL]) async {
        for url in urls {
            await uploadFile(url: url)
        }
    }

    func ingestDocument(_ document: Document) async {
        error = nil
        do {
            ingestJob = try await apiClient.ingestDocument(tenantId: tenantId, documentId: document.id)
        } catch {
            self.error = error.localizedDescription
        }
    }

    func deleteDocument(_ document: Document) async {
        error = nil
        do {
            try await apiClient.deleteDocument(tenantId: tenantId, documentId: document.id)
            documents.removeAll { $0.id == document.id }
        } catch {
            self.error = error.localizedDescription
        }
    }

    func refresh() async {
        await loadDocuments()
    }

    static var supportedTypes: [UTType] {
        [.pdf, .plainText, .html, .json, .commaSeparatedText,
         UTType(filenameExtension: "md") ?? .plainText,
         UTType(filenameExtension: "markdown") ?? .plainText,
         UTType(filenameExtension: "doc") ?? .data,
         UTType(filenameExtension: "docx") ?? .data]
    }
}
