using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata;
using Projet.Entities;
using System.ComponentModel;

namespace Projet.Context
{
    public class GAContext: DbContext
    {
        public GAContext(DbContextOptions<GAContext> options) : base(options)
        {
            // Création automatique de la base si elle n'existe pas
           // Database.EnsureCreated();
        }

        public GAContext()
        {
            // Création automatique de la base si elle n'existe pas
           // Database.EnsureCreated();
        }

        public DbSet<Admin> Admin { get; set; }
        public DbSet<Client> Client { get; set; }
        public DbSet<Terrain> Terrain { get; set; }

        //protected override void OnConfiguring(DbContextOptionsBuilder optionsBuilder)
        //{
        //    if (!optionsBuilder.IsConfigured)
        //    {
        //        optionsBuilder.UseLazyLoadingProxies();

        //        // Remplace la chaîne par ton serveur SQL et ta base
        //        optionsBuilder.UseSqlServer(@"Server=DESKTOP-4TVLJCM\SQLEXPRESS;Database=Tbena;Trusted_Connection=True;TrustServerCertificate=True;");
        //    }
        //}

        //************************************************************************
        protected override void OnModelCreating(ModelBuilder modelBuilder)
        {
            modelBuilder.Entity<Terrain>()
                .HasIndex(t => new { t.Longi, t.Lat })
                .IsUnique();

            base.OnModelCreating(modelBuilder);
        }

        //************************************************************************

    }
}
