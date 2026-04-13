import Foundation
import Security
import OSLog

private let logger = Logger(subsystem: "com.wikibase.ios", category: "AuthService")

@Observable
final class AuthService {
    private static let endpointKey = "com.wikibase.ios.endpoint"
    private static let apiKeyService = "com.wikibase.ios.apikey"
    private static let apiKeyAccount = "default"

    private(set) var endpoint: String?
    private(set) var apiKey: String?
    var isConfigured: Bool { endpoint != nil && apiKey != nil }

    init() {
        self.endpoint = UserDefaults.standard.string(forKey: Self.endpointKey)
        self.apiKey = Self.readKeychain()
    }

    func save(endpoint: String, apiKey: String) {
        self.endpoint = endpoint
        self.apiKey = apiKey
        UserDefaults.standard.set(endpoint, forKey: Self.endpointKey)
        Self.writeKeychain(apiKey)
        logger.info("Saved endpoint and API key")
    }

    func updateEndpoint(_ endpoint: String) {
        self.endpoint = endpoint
        UserDefaults.standard.set(endpoint, forKey: Self.endpointKey)
    }

    func updateAPIKey(_ apiKey: String) {
        self.apiKey = apiKey
        Self.writeKeychain(apiKey)
    }

    func clear() {
        endpoint = nil
        apiKey = nil
        UserDefaults.standard.removeObject(forKey: Self.endpointKey)
        Self.deleteKeychain()
        logger.info("Cleared stored credentials")
    }

    // MARK: - Keychain

    private static func writeKeychain(_ value: String) {
        deleteKeychain()

        guard let data = value.data(using: .utf8) else { return }

        let query: [String: Any] = [
            kSecClass as String: kSecClassGenericPassword,
            kSecAttrService as String: apiKeyService,
            kSecAttrAccount as String: apiKeyAccount,
            kSecValueData as String: data,
            kSecAttrAccessible as String: kSecAttrAccessibleWhenUnlockedThisDeviceOnly
        ]

        let status = SecItemAdd(query as CFDictionary, nil)
        if status != errSecSuccess {
            logger.error("Keychain write failed: \(status)")
        }
    }

    private static func readKeychain() -> String? {
        let query: [String: Any] = [
            kSecClass as String: kSecClassGenericPassword,
            kSecAttrService as String: apiKeyService,
            kSecAttrAccount as String: apiKeyAccount,
            kSecReturnData as String: true,
            kSecMatchLimit as String: kSecMatchLimitOne
        ]

        var result: AnyObject?
        let status = SecItemCopyMatching(query as CFDictionary, &result)

        guard status == errSecSuccess,
              let data = result as? Data,
              let string = String(data: data, encoding: .utf8) else {
            return nil
        }

        return string
    }

    private static func deleteKeychain() {
        let query: [String: Any] = [
            kSecClass as String: kSecClassGenericPassword,
            kSecAttrService as String: apiKeyService,
            kSecAttrAccount as String: apiKeyAccount
        ]
        SecItemDelete(query as CFDictionary)
    }
}
