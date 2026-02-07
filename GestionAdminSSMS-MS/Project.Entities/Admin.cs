using Microsoft.EntityFrameworkCore;
using System.ComponentModel.DataAnnotations;
using System.ComponentModel.DataAnnotations.Schema;

namespace Projet.Entities
{
    [Table("Admin")]
    [Index(nameof(Login), IsUnique = true)]
    public class Admin
    {
        [Key]
        [DatabaseGenerated(DatabaseGeneratedOption.Identity)]
        public int IdAdmin { get; set; }

        [Required]
        public string Login { get; set; }

        [Required]
        public string Password { get; set; }
        public Admin() { }

        public Admin(int idAdmin, string login, string password)
        {
            IdAdmin = idAdmin;
            Login = login;
            Password = password;
        }
    }
}
