import Foundation
import OSLog

private let logger = Logger(subsystem: "com.wikibase.ios", category: "APIClient")

enum APIError: LocalizedError {
    case invalidURL
    case invalidResponse
    case httpError(statusCode: Int, message: String?)
    case decodingError(Error)
    case networkError(Error)
    case unauthorized
    case notFound
    case serverError(String)

    var errorDescription: String? {
        switch self {
        case .invalidURL:
            "Invalid URL"
        case .invalidResponse:
            "Invalid server response"
        case .httpError(let code, let message):
            message ?? "HTTP error \(code)"
        case .decodingError(let error):
            "Failed to parse response: \(error.localizedDescription)"
        case .networkError(let error):
            error.localizedDescription
        case .unauthorized:
            "Unauthorized. Check your API key."
        case .notFound:
            "Resource not found"
        case .serverError(let message):
            message
        }
    }
}

@Observable
final class APIClient: Sendable {
    let baseURL: String
    let apiKey: String

    private var jsonDecoder: JSONDecoder {
        let decoder = JSONDecoder()
        decoder.dateDecodingStrategy = .custom { decoder in
            let container = try decoder.singleValueContainer()
            let dateString = try container.decode(String.self)
            if let date = ISO8601DateFormatter().date(from: dateString) {
                return date
            }
            let formatter = DateFormatter()
            formatter.dateFormat = "yyyy-MM-dd'T'HH:mm:ss.SSSZ"
            if let date = formatter.date(from: dateString) {
                return date
            }
            formatter.dateFormat = "yyyy-MM-dd"
            if let date = formatter.date(from: dateString) {
                return date
            }
            throw DecodingError.dataCorruptedError(
                in: container,
                debugDescription: "Cannot decode date: \(dateString)"
            )
        }
        return decoder
    }

    private var jsonEncoder: JSONEncoder {
        let encoder = JSONEncoder()
        encoder.dateEncodingStrategy = .iso8601
        return encoder
    }

    var isConnected: Bool {
        !baseURL.isEmpty && baseURL.hasPrefix("http")
    }

    init(baseURL: String, apiKey: String) {
        self.baseURL = baseURL
        self.apiKey = apiKey
    }

    private func requireConnection() throws {
        guard isConnected else {
            throw APIError.serverError("Not connected. Set your API endpoint in Settings.")
        }
    }

    // MARK: - Health

    func healthCheck() async throws -> HealthResponse {
        try await get("/health")
    }

    // MARK: - Tenants

    func getTenants() async throws -> [Tenant] {
        let envelope: Envelope<[Tenant]> = try await get("/tenants")
        return envelope.data ?? []
    }

    func getTenant(id: String) async throws -> Tenant {
        let envelope: Envelope<Tenant> = try await get("/tenants/\(id)")
        guard let data = envelope.data else {
            throw APIError.notFound
        }
        return data
    }

    // MARK: - Documents

    func getDocuments(page: Int = 1, pageSize: Int = 20) async throws -> PaginatedResponse<Document> {
        try await get("/documents?page=\(page)&page_size=\(pageSize)")
    }

    func getDocument(id: String) async throws -> Document {
        let envelope: Envelope<Document> = try await get("/documents/\(id)")
        guard let data = envelope.data else {
            throw APIError.notFound
        }
        return data
    }

    func uploadDocument(data fileData: Data, filename: String, mimeType: String, tags: [String] = []) async throws -> UploadResponse {
        try requireConnection()
        guard let url = URL(string: "\(baseURL)/documents/upload") else {
            throw APIError.invalidURL
        }

        var request = URLRequest(url: url)
        request.httpMethod = "POST"
        request.setValue("Bearer \(apiKey)", forHTTPHeaderField: "Authorization")

        let boundary = UUID().uuidString
        request.setValue("multipart/form-data; boundary=\(boundary)", forHTTPHeaderField: "Content-Type")

        var body = Data()

        // File part
        body.append("--\(boundary)\r\n".data(using: .utf8)!)
        body.append("Content-Disposition: form-data; name=\"file\"; filename=\"\(filename)\"\r\n".data(using: .utf8)!)
        body.append("Content-Type: \(mimeType)\r\n\r\n".data(using: .utf8)!)
        body.append(fileData)
        body.append("\r\n".data(using: .utf8)!)

        // Tags part
        if !tags.isEmpty {
            body.append("--\(boundary)\r\n".data(using: .utf8)!)
            body.append("Content-Disposition: form-data; name=\"tags\"\r\n\r\n".data(using: .utf8)!)
            body.append(tags.joined(separator: ",").data(using: .utf8)!)
            body.append("\r\n".data(using: .utf8)!)
        }

        body.append("--\(boundary)--\r\n".data(using: .utf8)!)
        request.httpBody = body

        let (responseData, response) = try await URLSession.shared.data(for: request)
        try validateResponse(response)

        return try jsonDecoder.decode(UploadResponse.self, from: responseData)
    }

    func deleteDocument(id: String) async throws {
        try await delete("/documents/\(id)")
    }

    // MARK: - Wiki Pages

    func getWikiPages(type: PageType? = nil, page: Int = 1, pageSize: Int = 50) async throws -> PaginatedResponse<WikiPage> {
        var path = "/wiki/pages?page=\(page)&page_size=\(pageSize)"
        if let type {
            path += "&type=\(type.rawValue)"
        }
        return try await get(path)
    }

    func getWikiPage(id: String) async throws -> WikiPage {
        let envelope: Envelope<WikiPage> = try await get("/wiki/pages/\(id)")
        guard let data = envelope.data else {
            throw APIError.notFound
        }
        return data
    }

    func searchWikiPages(query: String, types: [PageType]? = nil, tags: [String]? = nil) async throws -> [WikiPage] {
        let request = SearchRequest(
            query: query,
            types: types?.map(\.rawValue),
            tags: tags,
            page: 1,
            pageSize: 50
        )
        let envelope: Envelope<[WikiPage]> = try await post("/wiki/search", body: request)
        return envelope.data ?? []
    }

    // MARK: - Query

    func query(_ text: String, tier: QueryTier = .standard) async throws -> QueryResult {
        let request = QueryRequest(
            query: text,
            tier: tier.rawValue,
            maxSources: nil,
            tags: nil
        )
        let envelope: Envelope<QueryResult> = try await post("/query", body: request)
        guard let data = envelope.data else {
            throw APIError.serverError("No query result returned")
        }
        return data
    }

    // MARK: - Private Helpers

    private func get<T: Decodable>(_ path: String) async throws -> T {
        let request = try buildRequest(path: path, method: "GET")
        return try await execute(request)
    }

    private func post<T: Decodable, B: Encodable>(_ path: String, body: B) async throws -> T {
        var request = try buildRequest(path: path, method: "POST")
        request.httpBody = try jsonEncoder.encode(body)
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        return try await execute(request)
    }

    private func delete(_ path: String) async throws {
        let request = try buildRequest(path: path, method: "DELETE")
        let (_, response) = try await URLSession.shared.data(for: request)
        try validateResponse(response)
    }

    private func buildRequest(path: String, method: String) throws -> URLRequest {
        try requireConnection()
        guard let url = URL(string: "\(baseURL)\(path)") else {
            throw APIError.invalidURL
        }
        var request = URLRequest(url: url)
        request.httpMethod = method
        request.setValue("Bearer \(apiKey)", forHTTPHeaderField: "Authorization")
        request.setValue("application/json", forHTTPHeaderField: "Accept")
        request.timeoutInterval = 60
        return request
    }

    private func execute<T: Decodable>(_ request: URLRequest) async throws -> T {
        let (data, response): (Data, URLResponse)
        do {
            (data, response) = try await URLSession.shared.data(for: request)
        } catch {
            logger.error("Network error: \(error.localizedDescription)")
            throw APIError.networkError(error)
        }

        try validateResponse(response)

        do {
            return try jsonDecoder.decode(T.self, from: data)
        } catch {
            logger.error("Decoding error: \(error)")
            throw APIError.decodingError(error)
        }
    }

    private func validateResponse(_ response: URLResponse) throws {
        guard let httpResponse = response as? HTTPURLResponse else {
            throw APIError.invalidResponse
        }

        switch httpResponse.statusCode {
        case 200...299:
            return
        case 401:
            throw APIError.unauthorized
        case 404:
            throw APIError.notFound
        default:
            throw APIError.httpError(statusCode: httpResponse.statusCode, message: nil)
        }
    }
}
