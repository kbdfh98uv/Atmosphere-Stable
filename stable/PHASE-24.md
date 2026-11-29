# Fase 24 — preparación de validación y release (sin publicar)

Se consolidan los inventarios de los cinco perfiles, el perfil tools con DBI opcional y las variantes conjuntas ASCII y acentuada con identidad visual. Los ocho informes de verificación pertenecen al mismo commit. Se verifica que no falten ni sobren archivos, que los hashes coincidan, que las dos copias Hekate sean idénticas en las variantes localizadas y que los servicios permanezcan desactivados. Solo se publica el informe CI, no la SD completa. Se corrigen los enlaces de los avisos por perfil para que apunten a los textos de licencia efectivamente incluidos.

La checklist física y los borradores de notas de versión están en CONSOLE-VALIDATION.md, CHANGELOG.md y RELEASE-NOTES-DRAFT.md. El archivo release-readiness.json mantiene explícitamente abiertas las validaciones que no se pueden ejecutar en CI. El estado no autoriza merge ni release.
