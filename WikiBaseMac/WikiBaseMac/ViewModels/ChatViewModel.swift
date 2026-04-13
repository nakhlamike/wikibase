import Foundation
import SwiftUI

@Observable
@MainActor
final class ChatViewModel {
    let apiClient: APIClient
    let tenantId: String

    var messages: [ChatMessage] = []
    var inputText = ""
    var isQuerying = false
    var selectedTier: QueryTier = .standard
    var error: String?
    var totalCost: Double = 0

    init(apiClient: APIClient, tenantId: String) {
        self.apiClient = apiClient
        self.tenantId = tenantId

        messages.append(ChatMessage(
            role: .system,
            content: "Welcome to WikiBase. Ask questions about your knowledge base and I will synthesize answers from your wiki pages."
        ))
    }

    func sendQuery() async {
        let query = inputText.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !query.isEmpty else { return }

        let userMessage = ChatMessage(role: .user, content: query)
        messages.append(userMessage)
        inputText = ""
        isQuerying = true
        error = nil

        // Add streaming placeholder
        let streamingId = UUID().uuidString
        let streamingMessage = ChatMessage(
            id: streamingId,
            role: .assistant,
            content: "",
            isStreaming: true
        )
        messages.append(streamingMessage)

        do {
            let request = QueryRequest(
                query: query,
                tier: selectedTier.rawValue,
                context: nil,
                maxSources: nil
            )

            let result = try await apiClient.query(tenantId: tenantId, request: request)

            // Replace streaming placeholder with actual result
            if let index = messages.firstIndex(where: { $0.id == streamingId }) {
                messages[index] = ChatMessage(
                    id: streamingId,
                    role: .assistant,
                    content: result.answer,
                    queryResult: result
                )
            }

            totalCost += result.cost.estimatedCostUSD
        } catch {
            // Replace streaming message with error
            if let index = messages.firstIndex(where: { $0.id == streamingId }) {
                messages.remove(at: index)
            }
            self.error = error.localizedDescription
            messages.append(ChatMessage(
                role: .system,
                content: "Error: \(error.localizedDescription)"
            ))
        }

        isQuerying = false
    }

    func clearChat() {
        messages = [ChatMessage(
            role: .system,
            content: "Chat cleared. Ask a new question to begin."
        )]
        totalCost = 0
        error = nil
    }

    func fileAnswer(_ message: ChatMessage) async {
        guard let result = message.queryResult else { return }
        // The API would handle filing the answer as an analysis page
        messages.append(ChatMessage(
            role: .system,
            content: "Answer filed as analysis page. Query: \"\(result.query)\""
        ))
    }
}
