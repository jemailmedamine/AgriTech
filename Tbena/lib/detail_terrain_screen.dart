// lib/screens/detail_terrain_screen.dart
import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'dart:convert';
import '../models/terrain.dart';

class DetailTerrainScreen extends StatefulWidget {
  final Terrain terrain;

  const DetailTerrainScreen({super.key, required this.terrain});

  @override
  State<DetailTerrainScreen> createState() => _DetailTerrainScreenState();
}

class _DetailTerrainScreenState extends State<DetailTerrainScreen> {
  List<dynamic> meteoData = [];
  List<dynamic> maladieData = [];

  String? chatbotReply;
  bool isAskingRecommendation = false;

  bool isLoading = true;
  String? errorMessage;

  @override
  void initState() {
    super.initState();
    _fetchData();
  }

  Future<void> _fetchData() async {
    setState(() {
      isLoading = true;
      errorMessage = null;
    });

    final baseUrl = 'http://192.168.1.157:8760'; // adapte si émulateur (10.0.2.2)
    final terrainId = widget.terrain.idTerrain;

    try {
      final meteoRes = await http.get(
        Uri.parse('$baseUrl/maladie_resultat/meteo/terrain/$terrainId/future'),
      );

      final maladieRes = await http.get(
        Uri.parse('$baseUrl/maladie_resultat/resultat/terrain/$terrainId/future'),
      );

      if (meteoRes.statusCode == 200 && maladieRes.statusCode == 200) {
        setState(() {
          meteoData = jsonDecode(meteoRes.body);
          maladieData = jsonDecode(maladieRes.body);
          isLoading = false;
        });
      } else {
        setState(() {
          errorMessage =
          'Erreur serveur (${meteoRes.statusCode}/${maladieRes.statusCode})';
          isLoading = false;
        });
      }
    } catch (e) {
      setState(() {
        errorMessage = 'Erreur réseau : $e';
        isLoading = false;
      });
    }
  }

  Color _getMaladieColor(String? maladie) {
    final m = (maladie ?? '').trim().toLowerCase();
    return m == "pas de maladie" ? Colors.green.shade100 : Colors.red.shade100;
  }

  bool _hasSeriousDisease() {
    if (maladieData.isEmpty) return false;

    return maladieData.any((item) {
      final maladie = (item['maladie'] as String?)?.trim().toLowerCase() ?? '';
      return maladie.isNotEmpty && maladie != "pas de maladie";
    });
  }

  Future<void> _getRecommendation(String disease) async {
    setState(() {
      isAskingRecommendation = true;
      chatbotReply = null;
    });

    final url = 'http://192.168.1.157:8760/chatbot_service/api/chat';

    final body = {
      "message": "mon terrain a été attaqué par cette maladie données des recommandations",
      "disease": disease.trim(),
    };

    try {
      final response = await http.post(
        Uri.parse(url),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode(body),
      ).timeout(const Duration(seconds: 20));

      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        setState(() {
          chatbotReply = data['reply'] as String?;
        });
      } else {
        setState(() {
          chatbotReply =
          "Erreur lors de la récupération des recommandations (code ${response.statusCode})";
        });
      }
    } catch (e) {
      setState(() {
        chatbotReply = "Erreur réseau : $e";
      });
    } finally {
      setState(() {
        isAskingRecommendation = false;
      });

      if (chatbotReply != null && mounted) {
        _showRecommendationDialog(chatbotReply!);
      }
    }
  }

  void _showRecommendationDialog(String reply) {
    print(reply);
    showDialog(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text("Recommandations du conseiller"),
        scrollable: true,
        content: ConstrainedBox(
          constraints: BoxConstraints(
            maxHeight: MediaQuery.of(context).size.height * 0.65, // 65% de l'écran max
          ),
          child: SingleChildScrollView(
            child: SelectableText(
              reply,
              style: const TextStyle(
                height: 2,
                fontSize: 15,
              ),
            ),
          ),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context),
            child: const Text("Fermer"),
          ),
        ],
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
        contentPadding: const EdgeInsets.fromLTRB(24, 20, 24, 24),
        actionsPadding: const EdgeInsets.fromLTRB(16, 0, 16, 16),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text(widget.terrain.name),
        backgroundColor: Colors.green[700],
        foregroundColor: Colors.white,
        leading: IconButton(
          icon: const Icon(Icons.arrow_back),
          onPressed: () => Navigator.pop(context),
        ),
      ),
      body: isLoading
          ? const Center(child: CircularProgressIndicator())
          : errorMessage != null
          ? Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Text(
              errorMessage!,
              style: const TextStyle(color: Colors.red, fontSize: 16),
              textAlign: TextAlign.center,
            ),
            const SizedBox(height: 16),
            ElevatedButton(
              onPressed: _fetchData,
              child: const Text("Réessayer"),
            ),
          ],
        ),
      )
          : SingleChildScrollView(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            // Informations terrain
            Card(
              child: ListTile(
                leading: const Icon(Icons.landscape,
                    color: Colors.green, size: 40),
                title: Text(
                  widget.terrain.name,
                  style: const TextStyle(
                    fontSize: 22,
                    fontWeight: FontWeight.bold,
                  ),
                ),
                subtitle: Text(
                    "${widget.terrain.surface} ha • ${widget.terrain.description}"),
              ),
            ),

            const SizedBox(height: 24),

            // Section Météo
            const Text(
              "Prévisions météo (prochains jours / heures)",
              style: TextStyle(
                fontSize: 19,
                fontWeight: FontWeight.w700,
                color: Colors.black87,
              ),
            ),
            const SizedBox(height: 12),

            if (meteoData.isEmpty)
              const Padding(
                padding: EdgeInsets.symmetric(vertical: 16),
                child: Text(
                  "Aucune donnée météo disponible pour le moment",
                  style: TextStyle(color: Colors.grey, fontSize: 15),
                ),
              )
            else
              _buildMeteoByDays(context),

            const SizedBox(height: 32),

            // Section Maladies
            const Text(
              "Risques de maladies (prévisions)",
              style: TextStyle(
                  fontSize: 18, fontWeight: FontWeight.bold),
            ),
            const SizedBox(height: 8),

            if (maladieData.isEmpty)
              const Text(
                "Aucune donnée de maladie disponible",
                style: TextStyle(color: Colors.grey),
              )
            else
              Card(
                elevation: 2,
                child: Column(
                  children: maladieData.map((item) {
                    final maladie = item['maladie'] as String? ?? "Inconnu";
                    final bgColor = _getMaladieColor(maladie);

                    return Container(
                      color: bgColor,
                      child: ListTile(
                        leading: Icon(
                          maladie.trim().toLowerCase() ==
                              "pas de maladie"
                              ? Icons.check_circle
                              : Icons.warning_amber_rounded,
                          color: maladie.trim().toLowerCase() ==
                              "pas de maladie"
                              ? Colors.green[800]
                              : Colors.red[800],
                        ),
                        title: Text(
                          maladie,
                          style: TextStyle(
                            fontWeight: FontWeight.bold,
                            color: maladie.trim().toLowerCase() ==
                                "pas de maladie"
                                ? Colors.green[900]
                                : Colors.red[900],
                          ),
                        ),
                        subtitle: Column(
                          crossAxisAlignment:
                          CrossAxisAlignment.start,
                          children: [
                            Text(
                                "Date : ${DateTime.parse(item['jour'] as String).toLocal().toString().split(' ')[0]}"),
                            Text(item['description'] ??
                                "Pas de description"),
                          ],
                        ),
                      ),
                    );
                  }).toList(),
                ),
              ),

            const SizedBox(height: 100), // espace pour le FAB
          ],
        ),
      ),

      // Bouton Recommandations (seulement si maladie sérieuse détectée)
      floatingActionButton: _hasSeriousDisease()
          ? FloatingActionButton.extended(
        onPressed: isAskingRecommendation
            ? null
            : () {
          // Prendre la première maladie sérieuse
          final seriousDisease = maladieData.firstWhere(
                (item) =>
            (item['maladie'] as String?)?.trim().toLowerCase() !=
                "pas de maladie",
            orElse: () => {"maladie": "Pas de maladie"},
          );

          final diseaseName =
              seriousDisease['maladie'] as String? ?? "Inconnue";

          _getRecommendation(diseaseName);
        },
        label: isAskingRecommendation
            ? const SizedBox(
          width: 24,
          height: 24,
          child: CircularProgressIndicator(
            color: Colors.white,
            strokeWidth: 3,
          ),
        )
            : const Text("Recommandations"),
        icon: const Icon(Icons.tips_and_updates),
        backgroundColor: Colors.orange[800],
        foregroundColor: Colors.white,
      )
          : null,
    );
  }

  Widget _buildMeteoByDays(BuildContext context) {
    // Ton code original pour la météo reste inchangé
    final Map<String, List<dynamic>> groupedByDay = {};

    for (final item in meteoData) {
      final date = DateTime.parse(item['date_H'] as String).toLocal();
      final dayKey =
          "${date.year}-${date.month.toString().padLeft(2, '0')}-${date.day.toString().padLeft(2, '0')}";
      groupedByDay.putIfAbsent(dayKey, () => []).add(item);
    }

    final sortedDays = groupedByDay.keys.toList()
      ..sort((a, b) => b.compareTo(a));

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: sortedDays.map((dayKey) {
        final itemsForDay = groupedByDay[dayKey]!;
        final firstItem = itemsForDay.first;
        final date = DateTime.parse(firstItem['date_H'] as String).toLocal();

        final now = DateTime.now();
        final isToday = date.year == now.year &&
            date.month == now.month &&
            date.day == now.day;

        String dayLabel;
        if (isToday) {
          dayLabel = "Aujourd'hui";
        } else {
          switch (date.weekday) {
            case DateTime.monday:
              dayLabel = "Lundi";
              break;
            case DateTime.tuesday:
              dayLabel = "Mardi";
              break;
            case DateTime.wednesday:
              dayLabel = "Mercredi";
              break;
            case DateTime.thursday:
              dayLabel = "Jeudi";
              break;
            case DateTime.friday:
              dayLabel = "Vendredi";
              break;
            case DateTime.saturday:
              dayLabel = "Samedi";
              break;
            default:
              dayLabel = "Dimanche";
          }
          dayLabel += " ${date.day}/${date.month.toString().padLeft(2, '0')}";
        }

        return Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Padding(
              padding: const EdgeInsets.fromLTRB(0, 16, 0, 8),
              child: Text(
                dayLabel,
                style: TextStyle(
                  fontSize: 17,
                  fontWeight: FontWeight.w700,
                  color: isToday ? Colors.green.shade800 : Colors.blueGrey.shade800,
                ),
              ),
            ),

            SizedBox(
              height: 152,
              child: ListView.builder(
                scrollDirection: Axis.horizontal,
                physics: const BouncingScrollPhysics(),
                itemCount: itemsForDay.length,
                itemBuilder: (context, index) {
                  final item = itemsForDay[index];
                  final hourDate =
                  DateTime.parse(item['date_H'] as String).toLocal();
                  final hour = hourDate.hour;

                  IconData weatherIcon = Icons.wb_sunny_outlined;
                  Color iconColor = Colors.amber.shade700;

                  final precip = (item['precipitation_mm'] as num? ?? 0).toDouble();
                  final wind =
                  (item['wind_speed_10m_m_s'] as num? ?? 0).toDouble();

                  if (precip > 1.0) {
                    weatherIcon = Icons.thunderstorm_outlined;
                    iconColor = Colors.blue.shade700;
                  } else if (precip > 0.3) {
                    weatherIcon = Icons.grain;
                    iconColor = Colors.blue.shade500;
                  } else if (hour >= 19 || hour <= 6) {
                    weatherIcon = Icons.nights_stay_outlined;
                    iconColor = Colors.indigo.shade400;
                  } else if (wind > 10) {
                    weatherIcon = Icons.air;
                    iconColor = Colors.blueGrey.shade600;
                  }

                  return Padding(
                    padding: const EdgeInsets.only(right: 12),
                    child: Card(
                      elevation: 1.5,
                      shape: RoundedRectangleBorder(
                          borderRadius: BorderRadius.circular(16)),
                      child: Container(
                        width: 114,
                        padding: const EdgeInsets.symmetric(
                            vertical: 12, horizontal: 10),
                        child: Column(
                          mainAxisAlignment: MainAxisAlignment.spaceBetween,
                          children: [
                            Text(
                              "${hour.toString().padLeft(2, '0')} h",
                              style: TextStyle(
                                fontSize: 15,
                                fontWeight: FontWeight.w600,
                                color: Colors.grey.shade800,
                              ),
                            ),
                            Icon(weatherIcon, size: 38, color: iconColor),
                            Text(
                              "${(item['temperature_2m_c'] as num).toStringAsFixed(0)}°",
                              style: const TextStyle(
                                fontSize: 24,
                                fontWeight: FontWeight.bold,
                                height: 1.0,
                              ),
                            ),
                            Text(
                              "Hum: ${item['relative_humidity_2m_pct']} %",
                              style: TextStyle(
                                  fontSize: 12, color: Colors.grey.shade700),
                            ),
                            if (precip > 0 || wind > 6)
                              Row(
                                mainAxisAlignment: MainAxisAlignment.center,
                                children: [
                                  if (precip > 0)
                                    Text(
                                      "• ${precip.toStringAsFixed(1)} mm",
                                      style: TextStyle(
                                        fontSize: 11.5,
                                        color: Colors.blue.shade700,
                                      ),
                                    ),
                                  if (precip > 0 && wind > 6)
                                    const SizedBox(width: 6),
                                  if (wind > 6)
                                    Text(
                                      "• ${wind.toStringAsFixed(0)} m/s",
                                      style: TextStyle(
                                        fontSize: 11.5,
                                        color: Colors.blueGrey.shade700,
                                      ),
                                    ),
                                ],
                              )
                            else
                              const Text(
                                "—",
                                style:
                                TextStyle(fontSize: 11.5, color: Colors.grey),
                              ),
                          ],
                        ),
                      ),
                    ),
                  );
                },
              ),
            ),
          ],
        );
      }).toList(),
    );
  }
}