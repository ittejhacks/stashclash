import 'dart:math';
import 'package:flutter/material.dart';
import '../../core/theme/app_colors.dart';
import '../../core/theme/app_typography.dart';

class DripScoreRing extends StatelessWidget {
  final int score;
  final double size;

  const DripScoreRing({super.key, required this.score, this.size = 120});

  @override
  Widget build(BuildContext context) {
    final pct = score.clamp(0, 100) / 100;
    return SizedBox(
      width: size,
      height: size,
      child: CustomPaint(
        painter: _RingPainter(pct),
        child: Center(
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              Text('$score', style: AppTypography.numLarge.copyWith(fontSize: size * 0.28)),
              Text('DRIP', style: AppTypography.label.copyWith(fontSize: size * 0.09, color: AppColors.textTertiary)),
            ],
          ),
        ),
      ),
    );
  }
}

class _RingPainter extends CustomPainter {
  final double pct;
  _RingPainter(this.pct);

  @override
  void paint(Canvas canvas, Size size) {
    final center = Offset(size.width / 2, size.height / 2);
    final radius = size.width / 2 - 8;
    const strokeWidth = 6.0;
    final rect = Rect.fromCircle(center: center, radius: radius);

    // Track
    canvas.drawCircle(
      center,
      radius,
      Paint()
        ..color = AppColors.cardBorder
        ..style = PaintingStyle.stroke
        ..strokeWidth = strokeWidth,
    );

    // Progress arc
    final gradient = SweepGradient(
      startAngle: -pi / 2,
      endAngle: 3 * pi / 2,
      colors: const [AppColors.purple, AppColors.violet, AppColors.cyan],
    );

    canvas.drawArc(
      rect,
      -pi / 2,
      2 * pi * pct,
      false,
      Paint()
        ..shader = gradient.createShader(rect)
        ..style = PaintingStyle.stroke
        ..strokeWidth = strokeWidth
        ..strokeCap = StrokeCap.round,
    );

    // Glow dot at end
    if (pct > 0.02) {
      final angle = -pi / 2 + 2 * pi * pct;
      final dot = Offset(center.dx + radius * cos(angle), center.dy + radius * sin(angle));
      canvas.drawCircle(dot, 4, Paint()..color = AppColors.cyan);
      canvas.drawCircle(dot, 8, Paint()..color = AppColors.cyan.withOpacity(0.2));
    }
  }

  @override
  bool shouldRepaint(covariant _RingPainter old) => old.pct != pct;
}
