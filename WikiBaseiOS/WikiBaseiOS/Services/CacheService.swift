import Foundation
import OSLog

private let logger = Logger(subsystem: "com.wikibase.ios", category: "CacheService")

@Observable
final class CacheService {
    private let fileManager = FileManager.default
    private let cacheDirectory: URL
    private let pagesKey = "com.wikibase.ios.cachedPages"
    private let metadataKey = "com.wikibase.ios.cacheMetadata"

    private(set) var cachedPageCount: Int = 0
    private(set) var cacheSize: String = "0 KB"
    private(set) var lastSyncDate: Date?

    struct CacheMetadata: Codable {
        let lastSync: Date
        let pageCount: Int
        let totalSize: Int
    }

    init() {
        let paths = fileManager.urls(for: .cachesDirectory, in: .userDomainMask)
        cacheDirectory = paths[0].appendingPathComponent("com.wikibase.ios.cache", isDirectory: true)

        try? fileManager.createDirectory(at: cacheDirectory, withIntermediateDirectories: true)

        loadMetadata()
    }

    // MARK: - Pages Cache

    func cachePage(_ page: WikiPage) {
        let fileURL = cacheDirectory.appendingPathComponent("page_\(page.id).json")
        do {
            let data = try JSONEncoder().encode(page)
            try data.write(to: fileURL, options: .atomic)
            updateMetadata()
        } catch {
            logger.error("Failed to cache page \(page.id): \(error.localizedDescription)")
        }
    }

    func cachePages(_ pages: [WikiPage]) {
        for page in pages {
            cachePage(page)
        }
    }

    func getCachedPage(id: String) -> WikiPage? {
        let fileURL = cacheDirectory.appendingPathComponent("page_\(id).json")
        guard let data = try? Data(contentsOf: fileURL) else { return nil }
        return try? JSONDecoder().decode(WikiPage.self, from: data)
    }

    func getAllCachedPages() -> [WikiPage] {
        guard let files = try? fileManager.contentsOfDirectory(
            at: cacheDirectory,
            includingPropertiesForKeys: nil
        ) else { return [] }

        return files
            .filter { $0.lastPathComponent.hasPrefix("page_") && $0.pathExtension == "json" }
            .compactMap { url -> WikiPage? in
                guard let data = try? Data(contentsOf: url) else { return nil }
                return try? JSONDecoder().decode(WikiPage.self, from: data)
            }
            .sorted { ($0.updatedAt ?? .distantPast) > ($1.updatedAt ?? .distantPast) }
    }

    // MARK: - Documents Cache

    func cacheDocuments(_ documents: [Document]) {
        let fileURL = cacheDirectory.appendingPathComponent("documents.json")
        do {
            let data = try JSONEncoder().encode(documents)
            try data.write(to: fileURL, options: .atomic)
        } catch {
            logger.error("Failed to cache documents: \(error.localizedDescription)")
        }
    }

    func getCachedDocuments() -> [Document] {
        let fileURL = cacheDirectory.appendingPathComponent("documents.json")
        guard let data = try? Data(contentsOf: fileURL) else { return [] }
        return (try? JSONDecoder().decode([Document].self, from: data)) ?? []
    }

    // MARK: - Query Cache

    func cacheQueryResult(_ result: QueryResult) {
        let fileURL = cacheDirectory.appendingPathComponent("query_\(result.id).json")
        do {
            let data = try JSONEncoder().encode(result)
            try data.write(to: fileURL, options: .atomic)
        } catch {
            logger.error("Failed to cache query: \(error.localizedDescription)")
        }
    }

    // MARK: - Cache Management

    func clearCache() {
        do {
            let files = try fileManager.contentsOfDirectory(at: cacheDirectory, includingPropertiesForKeys: nil)
            for file in files {
                try fileManager.removeItem(at: file)
            }
            cachedPageCount = 0
            cacheSize = "0 KB"
            lastSyncDate = nil
            UserDefaults.standard.removeObject(forKey: metadataKey)
            logger.info("Cache cleared")
        } catch {
            logger.error("Failed to clear cache: \(error.localizedDescription)")
        }
    }

    // MARK: - Private

    private func loadMetadata() {
        guard let data = UserDefaults.standard.data(forKey: metadataKey),
              let metadata = try? JSONDecoder().decode(CacheMetadata.self, from: data) else {
            return
        }
        cachedPageCount = metadata.pageCount
        lastSyncDate = metadata.lastSync
        cacheSize = formatBytes(metadata.totalSize)
    }

    private func updateMetadata() {
        let files = (try? fileManager.contentsOfDirectory(
            at: cacheDirectory,
            includingPropertiesForKeys: [.fileSizeKey]
        )) ?? []

        let totalSize = files.compactMap { url -> Int? in
            try? url.resourceValues(forKeys: [.fileSizeKey]).fileSize
        }.reduce(0, +)

        let pageFiles = files.filter { $0.lastPathComponent.hasPrefix("page_") }

        let metadata = CacheMetadata(
            lastSync: .now,
            pageCount: pageFiles.count,
            totalSize: totalSize
        )

        cachedPageCount = metadata.pageCount
        cacheSize = formatBytes(metadata.totalSize)
        lastSyncDate = metadata.lastSync

        if let data = try? JSONEncoder().encode(metadata) {
            UserDefaults.standard.set(data, forKey: metadataKey)
        }
    }

    private func formatBytes(_ bytes: Int) -> String {
        let formatter = ByteCountFormatter()
        formatter.allowedUnits = [.useKB, .useMB]
        formatter.countStyle = .file
        return formatter.string(fromByteCount: Int64(bytes))
    }
}
