using Microsoft.AspNetCore.Http;
using Microsoft.AspNetCore.Mvc;
using Microsoft.AspNetCore.Mvc.Rendering;
using Projet.Entities;
using Projet.Enums;
using Projet.Services.Interfaces;

namespace WebGA.Controllers
{
    public class ClientController : Controller
    {
        private readonly IServiceClient clientSrv;

        public ClientController(IServiceClient clientSrv)
        {
            this.clientSrv = clientSrv;
        }

        // GET: ClientController
        public ActionResult Index()
        {
            return View(clientSrv.GetAll());
        }

        // GET: ClientController/Details/5
        public ActionResult Details(long id)
        {
            return View(clientSrv.GetById(id));
        }

        // Méthode privée réutilisable (à mettre dans ton controller)
        private void LoadStatutClientDropdown(object selectedValue = null)
        {
            var items = Enum.GetValues(typeof(Statut))
                            .Cast<Statut>()
                            .Select(e => new SelectListItem
                            {
                                Value = e.ToString(),     // "BLOCKED" ou "UNBLOCKED" → exactement ce que ta DB attend
                                Text = e == Statut.BLOCKED ? "Bloqué" : "Débloqué"   // affichage joli en français
                            })
                            .ToList();

            ViewBag.StatutClient = new SelectList(items, "Value", "Text", selectedValue);
        }

        // GET: ClientController/Create
        public ActionResult Create()
        {
            LoadStatutClientDropdown();
            return View();
        }

        // POST: ClientController/Create
        [HttpPost]
        [ValidateAntiForgeryToken]
        public ActionResult Create(Client client)
        {
            try
            {
                clientSrv.Add(client);
                clientSrv.Commit();
                return RedirectToAction(nameof(Index));
            }
            catch
            {
                LoadStatutClientDropdown();
                return View();
            }
        }

        // GET: ClientController/Edit/5
        public ActionResult Edit(long id)
        {
            var client = clientSrv.GetById(id);
            if (client == null) return NotFound();

            LoadStatutClientDropdown(client.StatutClient); // présélectionne la bonne valeur
            return View(client);
        }

        // POST: ClientController/Edit/5
        [HttpPost]
        [ValidateAntiForgeryToken]
        public ActionResult Edit(long id, Client client)
        {
            try
            {
                clientSrv.Update(client);
                clientSrv.Commit();
                return RedirectToAction(nameof(Index));
            }
            catch
            {
                return View();
            }
        }

        // GET: ClientController/Delete/5
        public ActionResult Delete(long id)
        {
            return View(clientSrv.GetById(id));
        }

        // POST: ClientController/Delete/5
        [HttpPost]
        [ValidateAntiForgeryToken]
        public ActionResult Delete(long id, Client client)
        {
            try
            {
                clientSrv.Delete(client);
                clientSrv.Commit();
                return RedirectToAction(nameof(Index));
            }
            catch
            {
                return View();
            }
        }
    }
}
