import Foundation

@Observable
final class AuthService: Sendable {
    private static let endpointKey = "com.wikibase.mac.endpoint"
    private static let apiKeyService = "com.wikibase.mac.apikey"
    private static let apiKeyAccount = "default"

    var endpoint: String? {
        UserDefaults.standard.string(forKey: Self.endpointKey)
    }

    var apiKey: String? {
        KeychainHelper.read(service: Self.apiKeyService, account: Self.apiKeyAccount)
    }

    var isConfigured: Bool {
        endpoint != nil && apiKey != nil
    }

    func save(endpoint: String, apiKey: String) {
        UserDefaults.standard.set(endpoint, forKey: Self.endpointKey)
        KeychainHelper.save(service: Self.apiKeyService, account: Self.apiKeyAccount, data: apiKey)
    }

    func clearCredentials() {
        UserDefaults.standard.removeObject(forKey: Self.endpointKey)
        KeychainHelper.delete(service: Self.apiKeyService, account: Self.apiKeyAccount)
    }
}
