using Microsoft.EntityFrameworkCore;
using Projet.Enums;
using System;
using System.Collections.Generic;
using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;
using System.Linq;
using System.Text;
using System.Text.Json.Serialization;
using System.Threading.Tasks;

namespace Projet.Entities
{
    [Table("Clients")]
    [Index(nameof(RefUnique), IsUnique = true)]
    [Index(nameof(Login), IsUnique = true)]
    public class Client
    {
        [Key]
        [DatabaseGenerated(DatabaseGeneratedOption.Identity)]
        public long IdClient { get; set; }

        [Required]
        [StringLength(255)]
        public string RefUnique { get; set; }

        [Required]
        [StringLength(20)]
        public string Tel { get; set; }

        [Required]
        [StringLength(100)]
        public string Nom { get; set; }

        [Required]
        [StringLength(100)]
        public string Prenom { get; set; }

        [Required]
        [StringLength(255)]
        public string Login { get; set; }

        [Required]
        [StringLength(255)]
        public string Pass { get; set; }

        [Required]
        [Column(TypeName = "varchar(20)")]
        [JsonConverter(typeof(JsonStringEnumConverter))]
        public Statut StatutClient { get; set; } = Statut.UNBLOCKED;

        [StringLength(255)]
        public string AdressLocale { get; set; }

        // Relations  
        //[InverseProperty("ClientNav")]
        public virtual ICollection<Terrain> Terrains { get; set; } = new HashSet<Terrain>();
    }
}
