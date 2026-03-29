import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../../../core/theme/app_colors.dart';
import '../../../core/theme/app_typography.dart';
import '../../../core/network/api_client.dart';
import '../../../shared/widgets/stash_button.dart';
import '../../dashboard/providers/dashboard_provider.dart';

class WithdrawSheet extends ConsumerStatefulWidget {
  const WithdrawSheet({super.key});
  @override
  ConsumerState<WithdrawSheet> createState() => _WithdrawSheetState();
}

class _WithdrawSheetState extends ConsumerState<WithdrawSheet> {
  final _ctrl = TextEditingController();
  bool _loading = false;
  bool _confirmed = false;
  String? _msg;

  Future<void> _withdraw() async {
    final amt = double.tryParse(_ctrl.text);
    if (amt == null || amt <= 0) return;
    setState(() { _loading = true; _msg = null; });
    try {
      await ref.read(apiClientProvider).post('/vault/withdraw', data: {'amount': amt});
      setState(() => _msg = 'Withdrawn. The villain arc has begun. 😈');
      ref.invalidate(dashboardProvider);
    } catch (e) {
      setState(() => _msg = 'Failed: $e');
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
          Text('Withdraw 💸', style: AppTypography.h3),
          const SizedBox(height: 16),
          // Consequences warning
          if (!_confirmed) ...[
            Container(
              padding: const EdgeInsets.all(16),
              decoration: BoxDecoration(borderRadius: BorderRadius.circular(16), color: AppColors.danger.withOpacity(0.08), border: Border.all(color: AppColors.danger.withOpacity(0.15))),
              child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                Text('⚠️ Consequences', style: AppTypography.bodyMedium.copyWith(color: AppColors.danger, fontWeight: FontWeight.w600)),
                const SizedBox(height: 8),
                _ConseqItem('−15 Drip Score'),
                _ConseqItem('Streak resets to 0'),
                _ConseqItem('Villain arc activates 😈'),
                _ConseqItem('Future value drops significantly'),
                _ConseqItem('You can redeem in 7 days of saving'),
              ]),
            ),
            const SizedBox(height: 16),
            TextField(controller: _ctrl, style: AppTypography.numMedium, keyboardType: TextInputType.number, decoration: const InputDecoration(hintText: 'Amount to withdraw')),
            const SizedBox(height: 24),
            StashButton(label: 'I understand, withdraw', loading: _loading, onPressed: () {
              if (_ctrl.text.isNotEmpty) setState(() => _confirmed = true);
            }),
            const SizedBox(height: 8),
            Center(child: TextButton(onPressed: () => Navigator.pop(context), child: Text('Never mind', style: AppTypography.bodyMedium.copyWith(color: AppColors.success)))),
          ],
          if (_confirmed && _msg == null) ...[
            Text('Are you really sure?', style: AppTypography.h3.copyWith(color: AppColors.danger)),
            const SizedBox(height: 8),
            Text('"This is your last chance to walk away."', style: AppTypography.bodySmall.copyWith(fontStyle: FontStyle.italic)),
            const SizedBox(height: 24),
            StashButton(label: 'Confirm Withdrawal', loading: _loading, onPressed: _withdraw),
            const SizedBox(height: 8),
            Center(child: TextButton(onPressed: () => Navigator.pop(context), child: Text('Actually, nah 💪', style: AppTypography.bodyMedium.copyWith(color: AppColors.success)))),
          ],
          if (_msg != null) ...[
            const SizedBox(height: 12),
            Text(_msg!, style: AppTypography.bodyMedium.copyWith(color: _msg!.contains('villain') ? AppColors.danger : AppColors.success)),
            const SizedBox(height: 16),
            StashButton(label: 'Close', onPressed: () => Navigator.pop(context)),
          ],
        ]),
      ),
    );
  }
}

class _ConseqItem extends StatelessWidget {
  final String text;
  const _ConseqItem(this.text);
  @override
  Widget build(BuildContext context) => Padding(
    padding: const EdgeInsets.only(bottom: 4),
    child: Row(children: [
      const Icon(Icons.arrow_right, color: AppColors.danger, size: 18),
      const SizedBox(width: 4),
      Expanded(child: Text(text, style: AppTypography.bodySmall)),
    ]),
  );
}
