import SwiftUI

struct SettingsView: View {
    @Environment(AuthService.self) private var authService
    @Environment(CacheService.self) private var cacheService
    @Environment(APIClient.self) private var apiClient

    @State private var endpoint = ""
    @State private var apiKey = ""
    @State private var isEditing = false
    @State private var showClearCacheConfirmation = false
    @State private var showDisconnectConfirmation = false
    @State private var healthStatus: String?
    @State private var isCheckingHealth = false
    @State private var serverVersion: String?

    var body: some View {
        NavigationStack {
            List {
                // Connection section
                connectionSection

                // Server section
                serverSection

                // Cache section
                cacheSection

                // About section
                aboutSection

                // Danger zone
                dangerSection
            }
            .listStyle(.insetGrouped)
            .navigationTitle("Settings")
            .navigationBarTitleDisplayMode(.large)
            .onAppear {
                endpoint = authService.endpoint ?? ""
                apiKey = authService.apiKey ?? ""
            }
        }
    }

    // MARK: - Connection

    private var connectionSection: some View {
        Section {
            VStack(alignment: .leading, spacing: 8) {
                HStack {
                    Label("API Endpoint", systemImage: "link")
                        .font(.subheadline.weight(.medium))
                    Spacer()
                    if isEditing {
                        Button("Save") {
                            saveChanges()
                            UINotificationFeedbackGenerator().notificationOccurred(.success)
                        }
                        .font(.subheadline.weight(.semibold))
                    } else {
                        Button("Edit") {
                            isEditing = true
                        }
                        .font(.subheadline)
                    }
                }

                if isEditing {
                    TextField("https://api.example.com", text: $endpoint)
                        .textFieldStyle(.roundedBorder)
                        .autocapitalization(.none)
                        .disableAutocorrection(true)
                        .keyboardType(.URL)
                        .font(.caption.monospaced())
                } else {
                    Text(authService.endpoint ?? "Not configured")
                        .font(.caption.monospaced())
                        .foregroundStyle(.secondary)
                }
            }

            VStack(alignment: .leading, spacing: 8) {
                Label("API Key", systemImage: "key")
                    .font(.subheadline.weight(.medium))

                if isEditing {
                    SecureField("Enter API key", text: $apiKey)
                        .textFieldStyle(.roundedBorder)
                        .font(.caption.monospaced())
                } else {
                    Text(maskedAPIKey)
                        .font(.caption.monospaced())
                        .foregroundStyle(.secondary)
                }
            }
        } header: {
            Text("Connection")
        } footer: {
            Text("Your API key is stored securely in the iOS Keychain.")
        }
    }

    // MARK: - Server

    private var serverSection: some View {
        Section("Server") {
            Button {
                checkHealth()
            } label: {
                HStack {
                    Label("Check Connection", systemImage: "antenna.radiowaves.left.and.right")
                        .font(.subheadline)

                    Spacer()

                    if isCheckingHealth {
                        ProgressView()
                            .scaleEffect(0.8)
                    } else if let status = healthStatus {
                        HStack(spacing: 4) {
                            Circle()
                                .fill(status == "healthy" ? .green : .red)
                                .frame(width: 8, height: 8)
                            Text(status.capitalized)
                                .font(.caption)
                                .foregroundStyle(.secondary)
                        }
                    }
                }
            }

            if let version = serverVersion {
                HStack {
                    Label("Server Version", systemImage: "server.rack")
                        .font(.subheadline)
                    Spacer()
                    Text(version)
                        .font(.caption.monospaced())
                        .foregroundStyle(.secondary)
                }
            }
        }
    }

    // MARK: - Cache

    private var cacheSection: some View {
        Section("Offline Cache") {
            HStack {
                Label("Cached Pages", systemImage: "doc.on.doc")
                    .font(.subheadline)
                Spacer()
                Text("\(cacheService.cachedPageCount)")
                    .font(.subheadline.monospacedDigit())
                    .foregroundStyle(.secondary)
            }

            HStack {
                Label("Cache Size", systemImage: "internaldrive")
                    .font(.subheadline)
                Spacer()
                Text(cacheService.cacheSize)
                    .font(.subheadline)
                    .foregroundStyle(.secondary)
            }

            if let lastSync = cacheService.lastSyncDate {
                HStack {
                    Label("Last Synced", systemImage: "arrow.triangle.2.circlepath")
                        .font(.subheadline)
                    Spacer()
                    Text(lastSync, format: .relative(presentation: .named))
                        .font(.caption)
                        .foregroundStyle(.secondary)
                }
            }

            Button(role: .destructive) {
                showClearCacheConfirmation = true
            } label: {
                Label("Clear Cache", systemImage: "trash")
                    .font(.subheadline)
            }
            .confirmationDialog("Clear Cache", isPresented: $showClearCacheConfirmation) {
                Button("Clear All Cached Data", role: .destructive) {
                    cacheService.clearCache()
                    UINotificationFeedbackGenerator().notificationOccurred(.success)
                }
            } message: {
                Text("This will remove all cached wiki pages and documents. They will be re-downloaded when you next open the app.")
            }
        }
    }

    // MARK: - About

    private var aboutSection: some View {
        Section("About") {
            HStack {
                Label("App Version", systemImage: "info.circle")
                    .font(.subheadline)
                Spacer()
                Text("1.0.0")
                    .font(.caption)
                    .foregroundStyle(.secondary)
            }

            HStack {
                Label("Platform", systemImage: "iphone")
                    .font(.subheadline)
                Spacer()
                Text("iOS 17+")
                    .font(.caption)
                    .foregroundStyle(.secondary)
            }

            HStack {
                Label("Build", systemImage: "hammer")
                    .font(.subheadline)
                Spacer()
                Text("SwiftUI")
                    .font(.caption)
                    .foregroundStyle(.secondary)
            }
        }
    }

    // MARK: - Danger

    private var dangerSection: some View {
        Section {
            Button(role: .destructive) {
                showDisconnectConfirmation = true
            } label: {
                Label("Disconnect", systemImage: "xmark.circle")
                    .font(.subheadline)
            }
            .confirmationDialog("Disconnect", isPresented: $showDisconnectConfirmation) {
                Button("Disconnect and Clear Data", role: .destructive) {
                    authService.clear()
                    cacheService.clearCache()
                }
            } message: {
                Text("This will remove your API key, endpoint, and all cached data. You will need to set up the connection again.")
            }
        } footer: {
            Text("Disconnecting removes all stored credentials and cached data.")
        }
    }

    // MARK: - Helpers

    private var maskedAPIKey: String {
        guard let key = authService.apiKey, key.count > 8 else {
            return "Not configured"
        }
        let prefix = String(key.prefix(4))
        let suffix = String(key.suffix(4))
        return "\(prefix)...\(suffix)"
    }

    private func saveChanges() {
        let trimmedEndpoint = endpoint.trimmingCharacters(in: .whitespacesAndNewlines)
        let trimmedKey = apiKey.trimmingCharacters(in: .whitespacesAndNewlines)

        if !trimmedEndpoint.isEmpty {
            authService.updateEndpoint(trimmedEndpoint)
        }
        if !trimmedKey.isEmpty {
            authService.updateAPIKey(trimmedKey)
        }
        isEditing = false
    }

    private func checkHealth() {
        isCheckingHealth = true
        healthStatus = nil

        Task {
            do {
                let response = try await apiClient.healthCheck()
                await MainActor.run {
                    healthStatus = response.status
                    serverVersion = response.version
                    isCheckingHealth = false
                }
            } catch {
                await MainActor.run {
                    healthStatus = "error"
                    isCheckingHealth = false
                }
            }
        }
    }
}
