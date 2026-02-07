require('dotenv').config({ quiet: true });

const cors = require('cors');
const express = require('express');
const mongoose = require('mongoose');
const cloudConfig = require('cloud-config-client');
const Eureka = require('eureka-js-client').Eureka;

async function loadConfig() {
    try {
        const config = await cloudConfig.load({
            endpoint: 'http://localhost:8888',
            application: 'maladie-resultat',
            profiles: ['default'],

        });
        console.log('Configuration chargée depuis Config Server');
        return config;
    } catch (err) {
        console.error('Erreur chargement config distante :', err);
        process.exit(1);
    }
}

async function startServer() {
    const config = await loadConfig();

    // Lecture des propriétés
    const port = parseInt(config.get('server.port'));
    const mongoUrl = config.get('mongo.database.url');
    const appName = config.get('spring.application.name');//appName.toUpperCase(),
    console.log("________________________________________________")
    console.log(appName.toUpperCase())
    console.log("________________________________________________")
    // Connexion MongoDB
    mongoose.connect(mongoUrl);
    const db = mongoose.connection;
    db.on('error', (error) => console.error('MongoDB error:', error));
    db.once('open', () => console.log('Connected to MongoDB'));

    const app = express();
    app.use(cors({
        origin: '*',
        methods: ['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS'],
        allowedHeaders: ['Content-Type', 'Authorization']
    }));

    app.use(express.json());

    const maladieRouter = require('./routes/routes_resultat');
    app.use('/resultat', maladieRouter);

    const meteoRouter = require('./routes/routes_meteo');
    app.use('/meteo', meteoRouter);

    app.use((req, res, next) => {
        console.log(`[${new Date().toISOString()}] ${req.method} ${req.originalUrl}`);
        next();
    });

    app.use((err, req, res, next) => {
        console.error('Express error:', err);
        res.status(500).json({ error: err.message });
    });


    // === Configuration Eureka 100% depuis Config Server ===
    const eurekaDefaultZone = config.get('eureka.client.service-url.defaultZone');//|| 'http://localhost:8765/eureka/';
    const eurekaUrl = new URL(eurekaDefaultZone);
    const eurekaHost = eurekaUrl.hostname; // || 'localhost';
    const eurekaPort = parseInt(eurekaUrl.port);// || 8765;

    const eurekaClient = new Eureka({
        instance: {
            app: appName.toUpperCase(),
            instanceId: `localhost:${appName.toLowerCase()}:${port}`,
            hostName: config.get('eureka.instance.hostName'),// || 'localhost',
            ipAddr: '127.0.0.1',
            port: {
                '$':port,
                '@enabled': true,
            },
            vipAddress: appName.toUpperCase(),
            statusPageUrl: `http://localhost:${port}/health`,
            healthCheckUrl: `http://localhost:${port}/health`,
            leaseRenewalIntervalInSeconds: parseInt(config.get('eureka.instance.leaseRenewalIntervalInSeconds') || 10),
            leaseExpirationDurationInSeconds: parseInt(config.get('eureka.instance.leaseExpirationDurationInSeconds') || 30),
            dataCenterInfo: {
                '@class': 'com.netflix.appinfo.InstanceInfo$DefaultDataCenterInfo',
                name: 'MyOwn'
            },
        },
        eureka: {
            host: eurekaHost,
            port: eurekaPort,
            servicePath: '/eureka/apps/',
        }
    });

    eurekaClient.logger.level('debug');
    eurekaClient.start((error) => {
        if (error) {
            console.error('Erreur enregistrement Eureka :', error);
        } else {
            console.log(`Microservice ${appName} enregistré dans Eureka sur le port ${port}`);
        }
    });

    app.set('trust proxy', true);
    app.listen(port, () => {
        console.log(`Server démarré sur http://localhost:${port}`);
    });
}

startServer();