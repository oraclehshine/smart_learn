class SearchResult {
  final String id;
  final String title;
  final String url;
  final String content;
  final String? source;
  final bool isSaved;

  const SearchResult({
    required this.id,
    required this.title,
    required this.url,
    required this.content,
    this.source,
    this.isSaved = false,
  });

  SearchResult copyWith({
    String? id,
    String? title,
    String? url,
    String? content,
    String? source,
    bool? isSaved,
  }) {
    return SearchResult(
      id: id ?? this.id,
      title: title ?? this.title,
      url: url ?? this.url,
      content: content ?? this.content,
      source: source ?? this.source,
      isSaved: isSaved ?? this.isSaved,
    );
  }

  Map<String, dynamic> toJson() => {
        'id': id,
        'title': title,
        'url': url,
        'content': content,
        'source': source,
        'is_saved': isSaved,
      };

  factory SearchResult.fromJson(Map<String, dynamic> json) => SearchResult(
        id: json['id'] as String,
        title: json['title'] as String? ?? '',
        url: json['url'] as String? ?? '',
        content: json['content'] as String? ?? '',
        source: json['source'] as String?,
        isSaved: json['is_saved'] as bool? ?? false,
      );
}

class SavedSearchContext {
  final String id;
  final String name;
  final String query;
  final List<SearchResult> results;
  final DateTime createdAt;

  const SavedSearchContext({
    required this.id,
    required this.name,
    required this.query,
    required this.results,
    required this.createdAt,
  });

  Map<String, dynamic> toJson() => {
        'id': id,
        'name': name,
        'query': query,
        'results': results.map((r) => r.toJson()).toList(),
        'created_at': createdAt.toIso8601String(),
      };

  factory SavedSearchContext.fromJson(Map<String, dynamic> json) =>
      SavedSearchContext(
        id: json['id'] as String,
        name: json['name'] as String,
        query: json['query'] as String,
        results: (json['results'] as List)
            .map((r) => SearchResult.fromJson(r as Map<String, dynamic>))
            .toList(),
        createdAt: DateTime.parse(json['created_at'] as String),
      );
}
