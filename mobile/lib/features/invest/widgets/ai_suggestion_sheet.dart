import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_animate/flutter_animate.dart';
import '../../../core/theme/app_colors.dart';
import '../../../core/theme/app_typography.dart';
import '../../../core/network/api_client.dart';
import '../../../shared/models/models.dart';

class AiSuggestionSheet extends ConsumerStatefulWidget {
  const AiSuggestionSheet({super.key});
  @override
  ConsumerState<AiSuggestionSheet> createState() => _AiSuggestionSheetState();
}

class _AiSuggestionSheetState extends ConsumerState<AiSuggestionSheet> {
  bool _loading = true;
  List<AiRecommendation> _recs = [];
  String? _msg;
  String? _disclaimer;
  String? _error;

  @override
  void initState() {
    super.initState();
    _fetch();
  }

  Future<void> _fetch() async {
    try {
      final res = await ref.read(apiClientProvider).get('/ai/suggest');
      setState(() {
        _recs = (res['recommendations'] as List? ?? []).map((e) => AiRecommendation.fromJson(e)).toList();
        _msg = res['message'];
        _disclaimer = res['disclaimer'];
        _loading = false;
      });
    } catch (e) {
      setState(() { _error = '$e'; _loading = false; });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Container(
      constraints: BoxConstraints(maxHeight: MediaQuery.of(context).size.height * 0.75),
      decoration: const BoxDecoration(color: AppColors.surface, borderRadius: BorderRadius.vertical(top: Radius.circular(24))),
      child: Padding(
        padding: const EdgeInsets.fromLTRB(24, 16, 24, 32),
        child: Column(mainAxisSize: MainAxisSize.min, crossAxisAlignment: CrossAxisAlignment.start, children: [
          Center(child: Container(width: 40, height: 4, decoration: BoxDecoration(borderRadius: BorderRadius.circular(2), color: AppColors.cardBorder))),
          const SizedBox(height: 20),
          Row(children: [
            const Icon(Icons.auto_awesome, color: AppColors.violet, size: 22),
            const SizedBox(width: 8),
            Text('AI Fund Picks', style: AppTypography.h3),
          ]),
          if (_msg != null) ...[const SizedBox(height: 6), Text(_msg!, style: AppTypography.bodySmall)],
          const SizedBox(height: 20),
          if (_loading) const Center(child: CircularProgressIndicator(color: AppColors.violet)),
          if (_error != null) Text(_error!, style: AppTypography.bodySmall.copyWith(color: AppColors.danger)),
          if (!_loading && _recs.isNotEmpty) ...[
            ..._recs.asMap().entries.map((entry) => Padding(
              padding: const EdgeInsets.only(bottom: 12),
              child: Container(
                padding: const EdgeInsets.all(16),
                decoration: BoxDecoration(borderRadius: BorderRadius.circular(16), color: AppColors.surfaceLight, border: Border.all(color: AppColors.violet.withOpacity(0.15))),
                child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                  Row(children: [
                    Expanded(child: Text(entry.value.fundName, style: AppTypography.bodyLarge.copyWith(fontWeight: FontWeight.w600))),
                    Text('${entry.value.allocationPct.toInt()}%', style: AppTypography.numSmall.copyWith(color: AppColors.violet)),
                  ]),
                  const SizedBox(height: 6),
                  Text(entry.value.reason, style: AppTypography.bodySmall),
                ]),
              ),
            ).animate().fadeIn(delay: (entry.key * 100).ms, duration: 300.ms).slideX(begin: 0.1)),
          ],
          if (_disclaimer != null) ...[
            const SizedBox(height: 16),
            Text(_disclaimer!, style: AppTypography.bodySmall.copyWith(fontStyle: FontStyle.italic, color: AppColors.textTertiary, fontSize: 10)),
          ],
        ]),
      ),
    );
  }
}
