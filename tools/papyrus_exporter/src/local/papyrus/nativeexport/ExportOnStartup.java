package local.papyrus.nativeexport;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.LinkOption;
import java.nio.file.Path;
import java.nio.file.attribute.FileTime;
import java.util.ArrayList;
import java.util.List;

import javax.imageio.ImageIO;

import org.eclipse.core.resources.IFolder;
import org.eclipse.core.resources.IProject;
import org.eclipse.core.resources.IResource;
import org.eclipse.core.resources.ResourcesPlugin;
import org.eclipse.core.runtime.NullProgressMonitor;
import org.eclipse.core.runtime.Platform;
import org.eclipse.emf.common.util.URI;
import org.eclipse.papyrus.infra.gmfdiag.export.actions.ExportAllDiagramsParameter;
import org.eclipse.papyrus.infra.gmfdiag.export.engine.ExportAllDiagramsEngine;
import org.eclipse.swt.widgets.Display;
import org.eclipse.ui.IStartup;
import org.eclipse.ui.PlatformUI;

/** Run Papyrus Desktop's own image-export engine after the workbench starts. */
public final class ExportOnStartup implements IStartup {
    private static final long TIMEOUT_MS = 180_000L;
    private static final int REQUIRED_STABLE_POLLS = 3;

    private final List<Path> outputDirectories = new ArrayList<>();
    private final List<Path> sourceModels = new ArrayList<>();
    private long deadline;
    private String lastSignature = "";
    private int stablePolls;
    private boolean finished;

    @Override
    public void earlyStartup() {
        Display.getDefault().asyncExec(() -> {
            try {
                startExport();
            } catch (Throwable error) {
                finish(false, error.toString());
            }
        });
    }

    private void startExport() throws Exception {
        sourceModels.add(requiredPath("papyrus.export.class.di"));
        sourceModels.add(requiredPath("papyrus.export.use_case.di"));
        outputDirectories.add(requiredPath("papyrus.export.class.output"));
        outputDirectories.add(requiredPath("papyrus.export.use_case.output"));

        for (Path directory : outputDirectories) {
            Files.createDirectories(directory);
        }

        IProject project = ResourcesPlugin.getWorkspace().getRoot().getProject("PapyrusNativeExport");
        if (!project.exists()) {
            project.create(null);
        }
        if (!project.isOpen()) {
            project.open(null);
        }

        IFolder modelFolder = project.getFolder("models");
        if (!modelFolder.exists()) {
            modelFolder.create(true, true, null);
        }
        Path workspaceModelDirectory = Path.of(modelFolder.getLocation().toOSString());
        for (Path sourceModel : sourceModels) {
            String baseName = sourceModel.getFileName().toString().replaceFirst("\\.di$", "");
            for (String extension : List.of(".di", ".uml", ".notation")) {
                Path sourceResource = sourceModel.resolveSibling(baseName + extension);
                if (!Files.isRegularFile(sourceResource)) {
                    throw new IOException("Papyrus model companion resource is missing: " + sourceResource);
                }
                Files.copy(sourceResource, workspaceModelDirectory.resolve(sourceResource.getFileName()),
                        java.nio.file.StandardCopyOption.REPLACE_EXISTING);
            }
        }

        List<IFolder> linkedFolders = new ArrayList<>();
        linkedFolders.add(linkOutputFolder(project.getFolder("classDiagram"), outputDirectories.get(0)));
        linkedFolders.add(linkOutputFolder(project.getFolder("useCaseDiagram"), outputDirectories.get(1)));

        var workbenchPage = PlatformUI.getWorkbench().getActiveWorkbenchWindow().getActivePage();
        List<Object> papyrusEditors = new ArrayList<>();
        List<Object> editorModelSets = new ArrayList<>();
        for (Path sourceModel : sourceModels) {
            var modelFile = project.getFile("models/" + sourceModel.getFileName());
            var ideBundle = Platform.getBundle("org.eclipse.ui.ide");
            if (ideBundle == null) {
                throw new IllegalStateException("Eclipse IDE editor bundle is unavailable");
            }
            Class<?> fileEditorInputType = ideBundle.loadClass("org.eclipse.ui.part.FileEditorInput");
            var inputConstructor = java.util.Arrays.stream(fileEditorInputType.getConstructors())
                    .filter(constructor -> constructor.getParameterCount() == 1
                            && constructor.getParameterTypes()[0].isInstance(modelFile))
                    .findFirst().orElseThrow();
            Object editorInput = inputConstructor.newInstance(modelFile);
            var openEditor = java.util.Arrays.stream(workbenchPage.getClass().getMethods())
                    .filter(method -> method.getName().equals("openEditor") && method.getParameterCount() == 2
                            && method.getParameterTypes()[0].isInstance(editorInput)
                            && method.getParameterTypes()[1] == String.class)
                    .findFirst().orElseThrow();
            Object editor = openEditor.invoke(workbenchPage, editorInput,
                    "org.eclipse.papyrus.infra.core.papyrusEditor");
            papyrusEditors.add(editor);
            Object editingDomain = editor.getClass().getMethod("getEditingDomain").invoke(editor);
            Object modelSet = editingDomain.getClass().getMethod("getResourceSet").invoke(editingDomain);
            editorModelSets.add(modelSet);
        }

        deadline = System.currentTimeMillis() + TIMEOUT_MS;
        Thread exporter = new Thread(() -> {
            try {
                List<List<Object>> diagramsByModel = new ArrayList<>();
                for (int i = 0; i < sourceModels.size(); i++) {
                    ExportAllDiagramsParameter parameter = new ExportAllDiagramsParameter(
                            URI.createPlatformResourceURI(
                                    "/" + project.getName() + "/models/" + sourceModels.get(i).getFileName(), true));
                    parameter.setOutputDirectory(linkedFolders.get(i));
                    parameter.setExportFormat("png");
                    parameter.setQualifiedName(false);
                    parameter.setDisplayStatus(false);

                    ExportAllDiagramsEngine engine = new ExportAllDiagramsEngine();
                    engine.initialise(parameter);
                    diagramsByModel.add(loadAndExport(engine, parameter, editorModelSets.get(i)));
                }
                validateRenderedImages();
                writeExportResult(diagramsByModel);
                Display.getDefault().asyncExec(() -> {
                    for (Object editor : papyrusEditors) {
                        workbenchPage.closeEditor((org.eclipse.ui.IEditorPart) editor, false);
                    }
                    PlatformUI.getWorkbench().close();
                });
            } catch (Throwable error) {
                finish(false, error.toString());
            }
        }, "PapyrusNativeDiagramExport");
        exporter.setDaemon(true);
        exporter.start();
    }

    private List<Object> loadAndExport(
            ExportAllDiagramsEngine engine, ExportAllDiagramsParameter parameter, Object modelSet) throws Exception {
        Class<?> modelSetType = ExportAllDiagramsParameter.class.getMethod("getModelSet").getReturnType();
        var parameterModelSet = ExportAllDiagramsParameter.class.getDeclaredField("modelSet");
        parameterModelSet.setAccessible(true);
        parameterModelSet.set(parameter, modelSet);

        Iterable<?> resources = (Iterable<?>) modelSetType.getMethod("getResources").invoke(modelSet);
        List<Object> diagrams = new ArrayList<>();
        List<String> loadedResources = new ArrayList<>();
        for (Object resource : resources) {
            Object resourceUri = resource.getClass().getMethod("getURI").invoke(resource);
            loadedResources.add(resourceUri.toString());
            Iterable<?> contents = (Iterable<?>) resource.getClass().getMethod("getContents").invoke(resource);
            for (Object root : contents) {
                Object eClass = root.getClass().getMethod("eClass").invoke(root);
                String typeName = (String) eClass.getClass().getMethod("getName").invoke(eClass);
                Object ePackage = eClass.getClass().getMethod("getEPackage").invoke(eClass);
                String typeUri = (String) ePackage.getClass().getMethod("getNsURI").invoke(ePackage);
                if ("Diagram".equals(typeName) && typeUri.contains("notation")) {
                    diagrams.add(root);
                }
            }
        }
        if (diagrams.size() != 1) {
            throw new IllegalStateException("Expected one Papyrus notation Diagram in " + parameter.getDiFileUri()
                    + ", found " + diagrams.size() + "; loaded resources=" + loadedResources);
        }

        // Use Papyrus Desktop's own ExportAllDiagramsEngine and GMF image renderer;
        // invoke its synchronous export API so batch mode can verify completed files.
        var export = ExportAllDiagramsEngine.class.getMethod("export", org.eclipse.core.runtime.IProgressMonitor.class, List.class);
        export.invoke(engine, new NullProgressMonitor(), diagrams);
        return diagrams;
    }

    private void validateRenderedImages() throws Exception {
        for (Path directory : outputDirectories) {
            List<Path> pngs;
            try (var stream = Files.list(directory)) {
                pngs = stream.filter(path -> path.getFileName().toString().toLowerCase().endsWith(".png")).toList();
            }
            if (pngs.size() != 1) {
                throw new IllegalStateException("Expected exactly one Papyrus PNG in " + directory + ", found " + pngs.size());
            }
            var image = ImageIO.read(pngs.get(0).toFile());
            if (image == null || image.getWidth() < 400 || image.getHeight() < 200) {
                throw new IllegalStateException("Papyrus produced a blank or undersized image: " + pngs.get(0));
            }
            long visiblePixels = 0;
            for (int y = 0; y < image.getHeight(); y += 3) {
                for (int x = 0; x < image.getWidth(); x += 3) {
                    int color = image.getRGB(x, y);
                    int alpha = (color >>> 24) & 0xff;
                    int red = (color >>> 16) & 0xff;
                    int green = (color >>> 8) & 0xff;
                    int blue = color & 0xff;
                    if (alpha > 0 && (red < 240 || green < 240 || blue < 240)) {
                        visiblePixels++;
                    }
                }
            }
            if (visiblePixels < 50) {
                throw new IllegalStateException("Papyrus diagram appears visually empty: " + pngs.get(0));
            }
        }
    }

    private void writeExportResult(List<List<Object>> diagramsByModel) throws Exception {
        Path resultFile = requiredPath("papyrus.export.result");
        StringBuilder json = new StringBuilder("{\n  \"status\": \"exported\",\n");
        json.append("  \"renderer\": \"Eclipse Papyrus Desktop ExportAllDiagramsEngine via GMF CopyToImageUtil\",\n");
        json.append("  \"source_models\": [\n    \"").append(escape(sourceModels.get(0).toString()));
        json.append("\",\n    \"").append(escape(sourceModels.get(1).toString())).append("\"\n  ],\n");
        String className = diagramName(diagramsByModel.get(0).get(0));
        String useCaseName = diagramName(diagramsByModel.get(1).get(0));
        json.append("  \"diagram_names\": [\n    \"").append(escape(className));
        json.append("\",\n    \"").append(escape(useCaseName)).append("\"\n  ],\n");
        json.append("  \"output_directories\": [\n    \"").append(escape(outputDirectories.get(0).toString()));
        json.append("\",\n    \"").append(escape(outputDirectories.get(1).toString())).append("\"\n  ],\n");
        json.append("  \"message\": \"Both Papyrus UML diagrams were rendered by the native export engine.\"\n}\n");
        Files.createDirectories(resultFile.getParent());
        Files.writeString(resultFile, json.toString(), StandardCharsets.UTF_8);
    }

    private String diagramName(Object diagram) throws Exception {
        return (String) diagram.getClass().getMethod("getName").invoke(diagram);
    }

    private IFolder linkOutputFolder(IFolder folder, Path outputDirectory) throws Exception {
        if (!folder.exists()) {
            folder.createLink(new org.eclipse.core.runtime.Path(outputDirectory.toString()), IResource.REPLACE, null);
        }
        return folder;
    }

    private Path requiredPath(String property) {
        String value = System.getProperty(property);
        if (value == null || value.isBlank()) {
            throw new IllegalStateException("Missing system property: " + property);
        }
        return Path.of(value).toAbsolutePath().normalize();
    }

    private void pollOutputs() {
        if (finished) {
            return;
        }

        try {
            String signature = outputSignature();
            if (hasOnePngPerDirectory(signature)) {
                if (signature.equals(lastSignature)) {
                    stablePolls++;
                } else {
                    lastSignature = signature;
                    stablePolls = 0;
                }
                if (stablePolls >= REQUIRED_STABLE_POLLS) {
                    finish(true, "");
                    return;
                }
            }
        } catch (Exception error) {
            finish(false, error.toString());
            return;
        }

        if (System.currentTimeMillis() >= deadline) {
            finish(false, "Timed out waiting for Papyrus to export both PNG diagrams");
            return;
        }
        Display.getDefault().timerExec(500, this::pollOutputs);
    }

    private String outputSignature() throws IOException {
        List<String> signatures = new ArrayList<>();
        for (Path directory : outputDirectories) {
            if (!Files.isDirectory(directory, LinkOption.NOFOLLOW_LINKS)) {
                return "";
            }
            List<Path> pngs;
            try (var stream = Files.list(directory)) {
                pngs = stream.filter(path -> path.getFileName().toString().toLowerCase().endsWith(".png")).sorted().toList();
            }
            if (pngs.size() != 1) {
                return "";
            }
            Path png = pngs.get(0);
            FileTime modified = Files.getLastModifiedTime(png);
            signatures.add(png.getFileName() + ":" + Files.size(png) + ":" + modified.toMillis());
        }
        return String.join("|", signatures);
    }

    private boolean hasOnePngPerDirectory(String signature) {
        return !signature.isEmpty() && signature.split("\\|").length == outputDirectories.size();
    }

    private void finish(boolean success, String message) {
        if (finished) {
            return;
        }
        finished = true;

        String resultValue = System.getProperty("papyrus.export.result");
        if (resultValue == null || resultValue.isBlank()) {
            System.err.println("Missing system property: papyrus.export.result");
            Display.getDefault().asyncExec(() -> PlatformUI.getWorkbench().close());
            return;
        }
        Path resultFile = Path.of(resultValue).toAbsolutePath().normalize();
        StringBuilder json = new StringBuilder();
        json.append("{\n  \"status\": \"").append(success ? "exported" : "error").append("\",\n");
        json.append("  \"renderer\": \"Eclipse Papyrus Desktop native export engine\",\n");
        json.append("  \"source_models\": [\n    \"").append(escape(sourceModels.size() > 0 ? sourceModels.get(0).toString() : ""));
        json.append("\",\n    \"").append(escape(sourceModels.size() > 1 ? sourceModels.get(1).toString() : "")).append("\"\n  ],\n");
        json.append("  \"output_directories\": [\n    \"").append(escape(outputDirectories.size() > 0 ? outputDirectories.get(0).toString() : ""));
        json.append("\",\n    \"").append(escape(outputDirectories.size() > 1 ? outputDirectories.get(1).toString() : "")).append("\"\n  ],\n");
        json.append("  \"message\": \"").append(escape(message)).append("\"\n}\n");

        try {
            Files.createDirectories(resultFile.getParent());
            Files.writeString(resultFile, json.toString(), StandardCharsets.UTF_8);
        } catch (IOException error) {
            System.err.println("Could not write Papyrus export result: " + error);
        }

        if (!success) {
            System.err.println("Papyrus image export failed: " + message);
        }
        Display.getDefault().asyncExec(() -> PlatformUI.getWorkbench().close());
    }

    private String escape(String value) {
        return value.replace("\\", "\\\\").replace("\"", "\\\"").replace("\r", "\\r").replace("\n", "\\n");
    }
}
