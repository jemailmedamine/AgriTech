// lib/screens/home_screen.dart
import 'package:flutter/material.dart';
import 'package:tbena/sidebar.dart';
import '../models/terrain.dart';
import 'package:tbena/main.dart';
import 'detail_terrain_screen.dart';

class HomeScreen extends StatelessWidget {
  final int clientId;
  final String clientName;
  final List<Terrain> terrains;

  const HomeScreen({
    super.key,
    required this.clientId,
    required this.clientName,
    required this.terrains,
  });

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text("Terrains de $clientName"),
        backgroundColor: Colors.green[700],
        foregroundColor: Colors.white,
        actions: [
          IconButton(
            icon: const Icon(Icons.logout),
            onPressed: () {
              // Retour direct à l'écran de login en VIDANT toute la pile
              Navigator.pushAndRemoveUntil(
                context,
                MaterialPageRoute(builder: (context) => const LoginScreen()),
                    (route) => false, // Supprime TOUTES les routes précédentes
              );
            },
          ),
        ],
      ),
      // ← On passe les 3 valeurs au Drawer
      drawer: MyDrawer(
        clientId: clientId,
        clientName: clientName,
        terrains: terrains,
      ),
      body: terrains.isEmpty
          ? const Center(child: Text("Aucun terrain enregistré", style: TextStyle(fontSize: 18)))
          : ListView.builder(
        padding: const EdgeInsets.all(16),
        itemCount: terrains.length,
        itemBuilder: (context, index) {
          final terrain = terrains[index];
          return Card(
            elevation: 5,
            margin: const EdgeInsets.only(bottom: 12),
            shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
            child: ListTile(
              contentPadding: const EdgeInsets.all(16),
              leading: Container(
                width: 60,
                height: 60,
                decoration: BoxDecoration(
                  color: Colors.green[100],
                  borderRadius: BorderRadius.circular(12),
                ),
                child: const Icon(Icons.landscape, size: 35, color: Colors.green),
              ),
              title: Text(
                terrain.name,
                style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 18),
              ),
              subtitle: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text("${terrain.surface} hectares"),
                  Text(terrain.description, maxLines: 2, overflow: TextOverflow.ellipsis),
                ],
              ),
              trailing: const Icon(Icons.arrow_forward_ios),
              onTap: () {
                Navigator.push(
                  context,
                  MaterialPageRoute(
                    builder: (context) => DetailTerrainScreen(terrain: terrain),
                  ),
                );
              },
            ),
          );
        },
      ),
      floatingActionButton: FloatingActionButton(
        backgroundColor: Colors.green[700],
        child: const Icon(Icons.add),
        onPressed: () {
          // Ajouter un terrain
        },
      ),
    );
  }
}