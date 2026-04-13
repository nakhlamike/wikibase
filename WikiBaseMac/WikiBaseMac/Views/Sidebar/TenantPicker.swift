import SwiftUI

struct TenantPicker: View {
    let tenants: [Tenant]
    @Binding var selectedId: String?

    var body: some View {
        if tenants.isEmpty {
            HStack {
                Image(systemName: "building.2")
                    .foregroundStyle(.secondary)
                Text("No tenants available")
                    .font(.subheadline)
                    .foregroundStyle(.secondary)
            }
        } else {
            Picker(selection: $selectedId) {
                ForEach(tenants) { tenant in
                    HStack(spacing: 8) {
                        Image(systemName: "building.2.fill")
                            .font(.caption)
                        VStack(alignment: .leading, spacing: 1) {
                            Text(tenant.name)
                                .font(.subheadline.weight(.medium))
                            Text(tenant.slug)
                                .font(.caption2)
                                .foregroundStyle(.secondary)
                        }
                    }
                    .tag(Optional(tenant.id))
                }
            } label: {
                Label("Tenant", systemImage: "building.2")
            }
            .pickerStyle(.menu)
        }
    }
}
