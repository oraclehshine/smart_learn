class ModelType {
  static const llm = 'default';
  static const image = 'image';
  static const embedding = 'embedding';
  static const video = 'video';

  static const List<String> all = [llm, image, embedding, video];

  static String displayName(String type) => switch (type) {
        llm => '默认模型',
        image => '生图模型',
        embedding => 'Embedding 模型',
        video => '视频模型',
        _ => type,
      };

  static String icon(String type) => switch (type) {
        llm => '⚙',
        image => '🎨',
        embedding => '📊',
        video => '🎬',
        _ => '⚙',
      };
}

class ModelConfig {
  final String id;
  final String type;
  final String? name;
  final String url;
  final String modelId;
  final String apiKey;
  final bool isDefault;
  final DateTime? createdAt;

  const ModelConfig({
    required this.id,
    required this.type,
    this.name,
    required this.url,
    required this.modelId,
    required this.apiKey,
    this.isDefault = false,
    this.createdAt,
  });

  String get displayName => name ?? ModelType.displayName(type);

  String get maskedKey {
    if (apiKey.length <= 7) return '***';
    return '${apiKey.substring(0, 3)}...${apiKey.substring(apiKey.length - 4)}';
  }

  Map<String, dynamic> toJson() => {
        'id': id,
        'type': type,
        'name': name,
        'url': url,
        'model_id': modelId,
        'api_key': apiKey,
        'is_default': isDefault,
        'created_at': createdAt?.toIso8601String(),
      };

  factory ModelConfig.fromJson(Map<String, dynamic> json) => ModelConfig(
        id: json['id'] as String,
        type: json['type'] as String,
        name: json['name'] as String?,
        url: json['url'] as String,
        modelId: json['model_id'] as String,
        apiKey: json['api_key'] as String,
        isDefault: json['is_default'] == true || json['is_default'] == 1,
        createdAt: json['created_at'] != null ? DateTime.tryParse(json['created_at'] as String) : null,
      );

  ModelConfig copyWith({
    String? id,
    String? type,
    String? name,
    String? url,
    String? modelId,
    String? apiKey,
    bool? isDefault,
  }) =>
      ModelConfig(
        id: id ?? this.id,
        type: type ?? this.type,
        name: name ?? this.name,
        url: url ?? this.url,
        modelId: modelId ?? this.modelId,
        apiKey: apiKey ?? this.apiKey,
        isDefault: isDefault ?? this.isDefault,
        createdAt: createdAt,
      );
}
