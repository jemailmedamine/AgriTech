using Microsoft.EntityFrameworkCore;
using Newtonsoft.Json;
using Projet.Context;
using Projet.Services.Interfaces;
using Projet.Services.Services;
using System.Text.Json.Serialization;

// Ajouts Steeltoe
using Steeltoe.Configuration.ConfigServer;  // Pour Config Server
using Steeltoe.Discovery.Eureka;// Pour Eureka

var builder = WebApplication.CreateBuilder(args);

// === AJOUT CONFIG SERVER (doit être avant les autres configs) ===
builder.Configuration.AddConfigServer();

// === 2. Configure les URLs d'écoute avec les configs chargées ===
builder.WebHost.ConfigureKestrel(options =>
{
    // Utilise le port du Config Server si présent, sinon fallback
    var port = builder.Configuration.GetValue<int>("server:port", 5000);
    options.ListenAnyIP(port);  // Écoute sur toutes les interfaces (important en Docker/prod)
});

// Add services to the container.

builder.Services.AddControllers();
// Learn more about configuring Swagger/OpenAPI at https://aka.ms/aspnetcore/swashbuckle
builder.Services.AddEndpointsApiExplorer();
builder.Services.AddSwaggerGen();

//////////////////////////////////////////////////////////////////////////
builder.Services.AddMvc().AddJsonOptions(options =>
{
    options.JsonSerializerOptions.ReferenceHandler = ReferenceHandler.IgnoreCycles;
});
//////////////////////////////////////////////////////////////////////////

builder.Services.AddDbContext<DbContext, GAContext>(options =>
       options.UseLazyLoadingProxies().UseSqlServer(builder.Configuration.GetConnectionString("DefaultConnection")));
// Injection de dépendance
builder.Services.AddScoped<IServiceAdmin, ServiceAdmin>();
builder.Services.AddScoped<IServiceClient, ServiceClient>();
builder.Services.AddScoped<IServiceTerrain, ServiceTerrain>();

builder.Services.AddScoped<IUnitOfWork, UnitOfWork>();
builder.Services.AddSingleton<Type>(t => typeof(GenericRepository<>));
//////////////////////////////////////////////////////////////////////////



//////////////////////////////////////////////////////////////////////////
// === AJOUT EUREKA DISCOVERY CLIENT ===
builder.Services.AddEurekaDiscoveryClient();

//////////////////////////////////////////////////////////////////////////


var app = builder.Build();

// Configure the HTTP request pipeline.
if (app.Environment.IsDevelopment())
{
    app.UseSwagger();
    app.UseSwaggerUI();
}

app.UseAuthorization();

app.MapControllers();

app.Run();
