enum ApprovalStatus { pending, approved, denied, expired }

class ApprovalRequest {
  final String id;
  final String toolName;
  final String description;
  final String riskLevel;
  final String riskLabel;
  final Map<String, dynamic>? params;
  final ApprovalStatus status;
  final DateTime? createdAt;

  const ApprovalRequest({
    required this.id,
    required this.toolName,
    required this.description,
    this.riskLevel = 'medium',
    this.riskLabel = '中等',
    this.params,
    this.status = ApprovalStatus.pending,
    this.createdAt,
  });

  ApprovalRequest copyWith({ApprovalStatus? status}) => ApprovalRequest(
        id: id,
        toolName: toolName,
        description: description,
        riskLevel: riskLevel,
        riskLabel: riskLabel,
        params: params,
        status: status ?? this.status,
        createdAt: createdAt,
      );

  factory ApprovalRequest.fromEvent(String id, Map<String, dynamic> data) => ApprovalRequest(
        id: id,
        toolName: data['tool_name'] as String? ?? 'unknown',
        description: data['description'] as String? ?? '',
        riskLevel: data['risk_level'] as String? ?? 'medium',
        riskLabel: data['risk_label'] as String? ?? '中等',
        params: data['params'] as Map<String, dynamic>?,
        createdAt: DateTime.now(),
      );
}
