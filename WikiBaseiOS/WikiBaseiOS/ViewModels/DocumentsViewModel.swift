import Foundation
import UniformTypeIdentifiers
import OSLog

private let logger = Logger(subsystem: "com.wikibase.ios", category: "DocumentsViewModel")

@Observable
final class DocumentsViewModel {
    var documents: [Document] = []
    var isLoading = false
    var isRefreshing = false
    var isUploading = false
    var uploadProgress: Double = 0
    var errorMessage: String?
    var showUploadSheet = false
    var showDeleteConfirmation = false
    var documentToDelete: Document?

    private var apiClient: APIClient?
    private var cacheService: CacheService?
    private var pollingTask: Task<Void, Never>?

    var processingDocuments: [Document] {
        documents.filter { $0.status == .processing || $0.status == .pending }
    }

    var completedDocuments: [Document] {
        documents.filter { $0.status == .completed }
    }

    var failedDocuments: [Document] {
        documents.filter { $0.status == .failed }
    }

    var hasProcessingDocuments: Bool {
        !processingDocuments.isEmpty
    }

    func configure(apiClient: APIClient, cacheService: CacheService) {
        self.apiClient = apiClient
        self.cacheService = cacheService
    }

    @MainActor
    func loadDocuments() async {
        guard !isLoading else { return }
        isLoading = true
        errorMessage = nil

        // Show cached data first
        if documents.isEmpty, let cache = cacheService {
            let cached = cache.getCachedDocuments()
            if !cached.isEmpty {
                documents = cached
            }
        }

        do {
            guard let apiClient else { return }
            let response = try await apiClient.getDocuments(pageSize: 100)
            documents = response.items
            cacheService?.cacheDocuments(response.items)

            if hasProcessingDocuments {
                startPolling()
            }

            logger.info("Loaded \(response.items.count) documents")
        } catch {
            logger.error("Failed to load documents: \(error.localizedDescription)")
            errorMessage = error.localizedDescription
        }

        isLoading = false
    }

    @MainActor
    func refresh() async {
        isRefreshing = true
        await loadDocuments()
        isRefreshing = false
    }

    @MainActor
    func uploadDocument(data: Data, filename: String, mimeType: String) async {
        isUploading = true
        uploadProgress = 0
        errorMessage = nil

        do {
            guard let apiClient else { return }

            // Simulate progress (real progress would need URLSessionDelegate)
            uploadProgress = 0.3

            let response = try await apiClient.uploadDocument(
                data: data,
                filename: filename,
                mimeType: mimeType
            )

            uploadProgress = 1.0
            logger.info("Uploaded document: \(response.documentId)")

            try? await Task.sleep(for: .milliseconds(500))
            await loadDocuments()
        } catch {
            logger.error("Upload failed: \(error.localizedDescription)")
            errorMessage = error.localizedDescription
        }

        isUploading = false
        uploadProgress = 0
    }

    @MainActor
    func deleteDocument(_ document: Document) async {
        do {
            guard let apiClient else { return }
            try await apiClient.deleteDocument(id: document.id)
            documents.removeAll { $0.id == document.id }
            cacheService?.cacheDocuments(documents)
            logger.info("Deleted document: \(document.id)")
        } catch {
            logger.error("Delete failed: \(error.localizedDescription)")
            errorMessage = error.localizedDescription
        }
    }

    func confirmDelete(_ document: Document) {
        documentToDelete = document
        showDeleteConfirmation = true
    }

    // MARK: - Polling

    private func startPolling() {
        stopPolling()
        pollingTask = Task { @MainActor [weak self] in
            while !Task.isCancelled {
                try? await Task.sleep(for: .seconds(5))
                guard let self, self.hasProcessingDocuments else { break }
                await self.loadDocuments()
            }
        }
    }

    func stopPolling() {
        pollingTask?.cancel()
        pollingTask = nil
    }

    // MARK: - File Type Support

    static var supportedTypes: [UTType] {
        [.pdf, .plainText, .utf8PlainText, .html, .json]
    }

    static func mimeType(for url: URL) -> String {
        let ext = url.pathExtension.lowercased()
        switch ext {
        case "pdf": return "application/pdf"
        case "txt", "md": return "text/plain"
        case "html", "htm": return "text/html"
        case "json": return "application/json"
        case "csv": return "text/csv"
        default: return "application/octet-stream"
        }
    }
}
