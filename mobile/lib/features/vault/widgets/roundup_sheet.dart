import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_animate/flutter_animate.dart';
import '../../../core/theme/app_colors.dart';
import '../../../core/theme/app_typography.dart';
import '../../../core/utils/formatters.dart';
import '../../../core/network/api_client.dart';
import '../../../shared/widgets/stash_button.dart';
import '../../dashboard/providers/dashboard_provider.dart';

class RoundupSheet extends ConsumerStatefulWidget {
  const RoundupSheet({super.key});
  @override
  ConsumerState<RoundupSheet> createState() => _RoundupSheetState();
}

class _RoundupSheetState extends ConsumerState<RoundupSheet> {
  final _ctrl = TextEditingController();
  bool _loading = false;
  Map<String, dynamic>? _result;

  Future<void> _roundup() async {
    final amt = double.tryParse(_ctrl.text);
    if (amt == null || amt <= 0) return;
    setState(() { _loading = true; _result = null; });
    try {
      final res = await ref.read(apiClientProvider).post('/roundups', data: {'spend_amount': amt});
      setState(() => _result = res);
      ref.invalidate(dashboardProvider);
    } catch (e) {
      setState(() => _result = {'error': '$e'});
    }
    setState(() => _loading = false);
  }

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: EdgeInsets.only(bottom: MediaQuery.of(context).viewInsets.bottom),
      decoration: const BoxDecoration(color: AppColors.surface, borderRadius: BorderRadius.vertical(top: Radius.circular(24))),
      child: Padding(
        padding: const EdgeInsets.fromLTRB(24, 16, 24, 32),
        child: Column(mainAxisSize: MainAxisSize.min, crossAxisAlignment: CrossAxisAlignment.start, children: [
          Center(child: Container(width: 40, height: 4, decoration: BoxDecoration(borderRadius: BorderRadius.circular(2), color: AppColors.cardBorder))),
          const SizedBox(height: 20),
          Text('Simulate round-up 🔄', style: AppTypography.h3),
          const SizedBox(height: 4),
          Text('Enter what you spent. We round up to ₹10.', style: AppTypography.bodySmall),
          const SizedBox(height: 20),
          TextField(
            controller: _ctrl,
            style: AppTypography.numMedium,
            keyboardType: const TextInputType.numberWithOptions(decimal: true),
            decoration: const InputDecoration(hintText: 'e.g. 47'),
          ),
          if (_result != null && _result!['error'] == null) ...[
            const SizedBox(height: 20),
            Container(
              padding: const EdgeInsets.all(16),
              decoration: BoxDecoration(borderRadius: BorderRadius.circular(16), color: AppColors.cyan.withOpacity(0.08), border: Border.all(color: AppColors.cyan.withOpacity(0.15))),
              child: Column(children: [
                _Row('You spent', '₹${_result!['spend_amount']}'),
                _Row('Rounded to', '₹${_result!['rounded_to']}'),
                const Divider(height: 16),
                _Row('Saved', '₹${_result!['roundup_amount']}', highlight: true),
                _Row('New vault', Fmt.inr(_result!['new_vault_balance'] ?? 0)),
              ]),
            ).animate().fadeIn(duration: 300.ms).slideY(begin: 0.2),
          ],
          if (_result != null && _result!['error'] != null)
            Padding(padding: const EdgeInsets.only(top: 12), child: Text('${_result!['error']}', style: AppTypography.bodySmall.copyWith(color: AppColors.danger))),
          const SizedBox(height: 24),
          StashButton(label: _result == null ? 'Calculate & Save' : 'Round Up Again', icon: Icons.sync_rounded, loading: _loading, onPressed: _roundup),
        ]),
      ),
    );
  }
}

class _Row extends StatelessWidget {
  final String label; final String value; final bool highlight;
  const _Row(this.label, this.value, {this.highlight = false});
  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 3),
      child: Row(mainAxisAlignment: MainAxisAlignment.spaceBetween, children: [
        Text(label, style: AppTypography.bodySmall),
        Text(value, style: highlight ? AppTypography.numSmall.copyWith(color: AppColors.cyan) : AppTypography.bodyMedium.copyWith(color: AppColors.textPrimary)),
      ]),
    );
  }
}
