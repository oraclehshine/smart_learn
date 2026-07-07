import 'dart:async';
import 'dart:convert';
import 'package:dio/dio.dart';
import '../models/search_result.dart';

class QueryEvent {
  final String type;
  final Map<String, dynamic>? data;
  final String? token;
  final String? error;

  const QueryEvent({required this.type, this.data, this.token, this.error});
}

class AIService {
  final Dio _dio = Dio(BaseOptions(
    baseUrl: 'http://127.0.0.1:8002',
    connectTimeout: const Duration(seconds: 10),
    receiveTimeout: const Duration(seconds: 300),
    headers: {'Content-Type': 'application/json'},
  ));

  bool _isReady = false;

  bool get isReady => _isReady;

  Future<bool> healthCheck() async {
    try {
      final resp = await _dio.get('/health');
      _isReady = resp.statusCode == 200;
      return _isReady;
    } catch (_) {
      _isReady = false;
      return false;
    }
  }

  /// SSE streaming query to the AI backend.
  Stream<QueryEvent> postQuery(
    String query, {
    String? agent,
    Map<String, dynamic>? extra,
  }) async* {
    try {
      final body = <String, dynamic>{
        'query_text': query,
        if (agent != null) 'agent': agent,
        if (extra != null) 'extra_context': extra,
      };

      final resp = await _dio.post(
        '/api/ai/query',
        data: jsonEncode(body),
        options: Options(
          responseType: ResponseType.stream,
          headers: {'Accept': 'text/event-stream'},
        ),
      );

      final stream = resp.data.stream as Stream<List<int>>;
      final lines = stream
          .transform(utf8.decoder)
          .transform(const LineSplitter());

      String? eventType;
      StringBuffer dataBuffer = StringBuffer();

      await for (final line in lines) {
        if (line.startsWith('event: ')) {
          eventType = line.substring(7).trim();
        } else if (line.startsWith('data: ')) {
          dataBuffer.write(line.substring(6));
        } else if (line.isEmpty) {
          // Empty line = end of event
          if (dataBuffer.isNotEmpty) {
            yield _parseEvent(eventType ?? 'message', dataBuffer.toString());
            dataBuffer = StringBuffer();
          }
          eventType = null;
        }
      }
    } catch (e) {
      yield QueryEvent(type: 'error', error: e.toString());
    }
  }

  QueryEvent _parseEvent(String type, String data) {
    try {
      final parsed = jsonDecode(data);
      return QueryEvent(type: type, data: parsed as Map<String, dynamic>);
    } catch (_) {
      return QueryEvent(type: type, token: data);
    }
  }

  /// Confirm an approval request.
  Future<void> confirmApproval(String id) async {
    await _dio.post('/api/approval/$id/confirm');
  }

  /// Cancel an approval request.
  Future<void> cancelApproval(String id) async {
    await _dio.post('/api/approval/$id/cancel');
  }

  /// Execute a web search via the backend.
  Future<List<SearchResult>> search({
    required String query,
    int maxResults = 10,
    bool includeAnswer = true,
  }) async {
    try {
      await _dio.post('/api/ai/query', data: {
        'query_text': query,
        'agent': 'search',
        'search_params': {
          'query': query,
          'max_results': maxResults,
          'include_answer': includeAnswer,
        },
      });
      return [];
    } catch (_) {
      return [];
    }
  }

  void dispose() {
    _dio.close();
  }
}
