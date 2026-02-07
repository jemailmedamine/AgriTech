using System;
using System.Collections.Generic;
using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;
using System.Linq;
using System.Text;
using System.Threading.Tasks;

namespace Projet.Entities
{
    [Table("Terrains")]
    public class Terrain
    {
        [Key]
        [DatabaseGenerated(DatabaseGeneratedOption.Identity)]
        public long IdTerrain { get; set; }

        [Required]
        public double Longi { get; set; }

        [Required]
        public double Lat { get; set; }

        [Required]
        public double Surface { get; set; }


        public string Name { get; set; }

        [Required]
        [Column(TypeName = "TEXT")]
        public string Description { get; set; }

        [ForeignKey("ClientId")]
        //[InverseProperty("Terrains")]
        public virtual Client? Client { get; set; }
        public long ClientId { get; set; }


    }
}
