import SwiftUI
import UniformTypeIdentifiers

struct UploadView: View {
    @Bindable var viewModel: DocumentsViewModel
    @Environment(\.dismiss) private var dismiss
    @State private var isDragOver = false
    @State private var selectedFiles: [URL] = []

    var body: some View {
        VStack(spacing: 24) {
            // Header
            HStack {
                Text("Upload Documents")
                    .font(.title2.bold())
                Spacer()
                Button("Done") { dismiss() }
                    .keyboardShortcut(.cancelAction)
            }

            // Drop zone
            dropZone

            // Selected files list
            if !selectedFiles.isEmpty {
                selectedFilesList
            }

            // Upload progress
            if viewModel.isUploading {
                uploadProgressSection
            }

            // Error message
            if let error = viewModel.error {
                Label(error, systemImage: "exclamationmark.triangle.fill")
                    .foregroundStyle(.red)
                    .font(.subheadline)
            }

            // Actions
            HStack {
                Button("Choose Files...") {
                    openFilePicker()
                }
                .buttonStyle(.bordered)

                Spacer()

                Button("Upload \(selectedFiles.count) File\(selectedFiles.count == 1 ? "" : "s")") {
                    Task {
                        await viewModel.uploadFiles(urls: selectedFiles)
                        selectedFiles = []
                    }
                }
                .buttonStyle(.borderedProminent)
                .disabled(selectedFiles.isEmpty || viewModel.isUploading)
            }
        }
        .padding(24)
        .frame(width: 560, height: 500)
    }

    // MARK: - Drop Zone

    private var dropZone: some View {
        VStack(spacing: 16) {
            Image(systemName: isDragOver ? "arrow.down.doc.fill" : "arrow.down.doc")
                .font(.system(size: 40))
                .foregroundStyle(isDragOver ? Color.accentColor : Color.secondary)
                .symbolEffect(.bounce, value: isDragOver)

            Text("Drop files here")
                .font(.title3.weight(.medium))

            Text("or click \"Choose Files\" below")
                .font(.subheadline)
                .foregroundStyle(.secondary)

            HStack(spacing: 8) {
                ForEach(["PDF", "MD", "TXT", "HTML", "DOCX"], id: \.self) { format in
                    Text(format)
                        .font(.caption2.weight(.medium))
                        .padding(.horizontal, 8)
                        .padding(.vertical, 3)
                        .background(.quaternary, in: Capsule())
                }
            }
        }
        .frame(maxWidth: .infinity)
        .frame(height: 200)
        .background(
            RoundedRectangle(cornerRadius: 12)
                .fill(isDragOver ? Color.accentColor.opacity(0.05) : Color(nsColor: .controlBackgroundColor))
        )
        .overlay(
            RoundedRectangle(cornerRadius: 12)
                .strokeBorder(
                    isDragOver ? Color.accentColor : Color.secondary.opacity(0.2),
                    style: StrokeStyle(lineWidth: 2, dash: [8, 4])
                )
        )
        .onDrop(of: [.fileURL], isTargeted: $isDragOver) { providers in
            handleDrop(providers)
            return true
        }
    }

    // MARK: - Selected Files List

    private var selectedFilesList: some View {
        VStack(alignment: .leading, spacing: 8) {
            Text("Selected Files")
                .font(.headline)

            ForEach(selectedFiles, id: \.absoluteString) { url in
                HStack(spacing: 8) {
                    Image(systemName: "doc")
                        .foregroundStyle(.secondary)
                    VStack(alignment: .leading, spacing: 1) {
                        Text(url.lastPathComponent)
                            .font(.subheadline)
                            .lineLimit(1)
                        if let size = fileSize(url) {
                            Text(size)
                                .font(.caption)
                                .foregroundStyle(.secondary)
                        }
                    }
                    Spacer()
                    Button {
                        selectedFiles.removeAll { $0 == url }
                    } label: {
                        Image(systemName: "xmark.circle.fill")
                            .foregroundStyle(.secondary)
                    }
                    .buttonStyle(.plain)
                }
                .padding(.horizontal, 10)
                .padding(.vertical, 6)
                .background(Color(nsColor: .controlBackgroundColor), in: RoundedRectangle(cornerRadius: 6))
            }
        }
    }

    // MARK: - Upload Progress

    private var uploadProgressSection: some View {
        VStack(spacing: 8) {
            ProgressView(value: viewModel.uploadProgress) {
                Text("Uploading...")
                    .font(.subheadline)
            }
            .progressViewStyle(.linear)

            Text("\(Int(viewModel.uploadProgress * 100))%")
                .font(.caption.monospaced())
                .foregroundStyle(.secondary)
        }
    }

    // MARK: - Actions

    private func openFilePicker() {
        let panel = NSOpenPanel()
        panel.allowsMultipleSelection = true
        panel.canChooseDirectories = false
        panel.allowedContentTypes = DocumentsViewModel.supportedTypes
        panel.message = "Select documents to upload to WikiBase"

        if panel.runModal() == .OK {
            selectedFiles.append(contentsOf: panel.urls)
        }
    }

    private func handleDrop(_ providers: [NSItemProvider]) {
        for provider in providers {
            provider.loadItem(forTypeIdentifier: "public.file-url") { item, _ in
                if let data = item as? Data,
                   let url = URL(dataRepresentation: data, relativeTo: nil) {
                    DispatchQueue.main.async {
                        selectedFiles.append(url)
                    }
                }
            }
        }
    }

    private func fileSize(_ url: URL) -> String? {
        guard let attrs = try? FileManager.default.attributesOfItem(atPath: url.path),
              let size = attrs[.size] as? Int64 else {
            return nil
        }
        return ByteCountFormatter.string(fromByteCount: size, countStyle: .file)
    }
}
