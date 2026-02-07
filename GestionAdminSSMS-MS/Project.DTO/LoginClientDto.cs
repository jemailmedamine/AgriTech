using System.ComponentModel.DataAnnotations;

namespace Project.DTO
{
    public class LoginClientDto
    {
        [Required]
        public string login { get; set; } = string.Empty;

        [Required]
        public string pass { get; set; } = string.Empty;
    }
}
