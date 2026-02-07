using Microsoft.AspNetCore.Http;
using Microsoft.AspNetCore.Mvc;
using Microsoft.EntityFrameworkCore.Metadata;
using Projet.Entities;
using Projet.Services.Interfaces;

namespace WebGA.Controllers
{
    public class AdminController : Controller
    {
        private readonly IServiceAdmin adminSrv;

        public AdminController(IServiceAdmin adminSrv)
        {
            this.adminSrv = adminSrv;
        }

        // GET: AdminController
        public ActionResult Index()
        {
            return View(adminSrv.GetAll());
        }

        // GET: AdminController/Details/5
        public ActionResult Details(int id)
        {
            return View(adminSrv.GetById(id));
        }

        // GET: AdminController/Create
        public ActionResult Create()
        {
            return View();
        }

        // POST: AdminController/Create
        [HttpPost]
        [ValidateAntiForgeryToken]
        public ActionResult Create(Admin admin)
        {
            try
            {
                adminSrv.Add(admin);
                adminSrv.Commit();
                return RedirectToAction(nameof(Index));
            }
            catch
            {
                return View();
            }
        }

        // GET: AdminController/Edit/5
        public ActionResult Edit(int id)
        {
            return View(adminSrv.GetById(id));
        }

        // POST: AdminController/Edit/5
        [HttpPost]
        [ValidateAntiForgeryToken]
        public ActionResult Edit(int id, Admin admin)
        {
            try
            {
                adminSrv.Update(admin);
                adminSrv.Commit();
                return RedirectToAction(nameof(Index));
            }
            catch
            {
                return View();
            }
        }

        // GET: AdminController/Delete/5
        public ActionResult Delete(int id)
        {
            return View(adminSrv.GetById(id));
        }

        // POST: AdminController/Delete/5
        [HttpPost]
        [ValidateAntiForgeryToken]
        public ActionResult Delete(int id, Admin admin)
        {
            try
            {
                adminSrv.Delete(admin);
                adminSrv.Commit();
                return RedirectToAction(nameof(Index));
            }
            catch
            {
                return View();
            }
        }
    }
}
