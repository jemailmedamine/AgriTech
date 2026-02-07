import 'package:flutter/material.dart';

import './home_screen.dart';
import './stores_list_screen.dart';
import 'main.dart';
import 'models/terrain.dart';


class MyDrawer extends StatelessWidget {
  final int clientId;
  final String clientName;
  final List<Terrain> terrains;

  const MyDrawer({
    super.key,
    required this.clientId,
    required this.clientName,
    required this.terrains,
  });

  @override
  Widget build(BuildContext context) {
    return Drawer(
      child: ListView(
        padding: EdgeInsets.zero,
        children: [
          DrawerHeader(
            decoration: BoxDecoration(color: Colors.green.shade700),
            padding: const EdgeInsets.all(16),               // ← ajoute un padding interne raisonnable
            child: Column(
              mainAxisAlignment: MainAxisAlignment.center,
              children: const [
                Icon(Icons.agriculture, size: 80, color: Colors.white),  // ← 80 au lieu de 100
                SizedBox(height: 12),                                    // ← réduit de 16 à 12
                Text(
                  'Mon App Agri',
                  style: TextStyle(
                    color: Colors.white,
                    fontSize: 22,                                        // ← 22 au lieu de 24
                    fontWeight: FontWeight.bold,
                  ),
                ),
              ],
            ),
          ),

          ListTile(
            leading: const Icon(Icons.home, color: Colors.green,size: 30),
            title: const Text('Accueil',style:TextStyle(fontSize: 24)),
            onTap: () {
              Navigator.pop(context); // ferme le drawer
              Navigator.pushReplacement(
                context,
                MaterialPageRoute(
                  builder: (context) => HomeScreen(
                    clientId: clientId,
                    clientName: clientName,
                    terrains: terrains,
                  ),
                ),
              );
            },
          ),

          ListTile(
            leading: const Icon(Icons.store, color: Colors.green,size: 30),
            title: const Text('Liste des magasins',style:TextStyle(fontSize: 24)),
            onTap: () {
              Navigator.pop(context);
              // Si StoresListScreen a aussi besoin des mêmes données → passe-les aussi
              Navigator.pushReplacement(
                context,
                MaterialPageRoute(
                  builder: (context) => StoresListScreen(
                    clientId: clientId,
                    clientName: clientName,
                    terrains: terrains,
                  ),
                ),
              );
            },
          ),
          ListTile(
            leading: const Icon(Icons.logout, color: Colors.red,size: 30,),
            title: const Text('Déconnexion',style:TextStyle(fontSize: 24)),
            onTap: () {
              Navigator.pop(context);
              Navigator.pushAndRemoveUntil(
                context,
                MaterialPageRoute(builder: (context) => const LoginScreen()),
                    (route) => false,
              );
            },
          ),
        ],
      ),

    );
  }
}