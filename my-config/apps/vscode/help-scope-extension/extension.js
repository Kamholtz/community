const vscode = require("vscode");

exports.activate = function (context) {
    context.subscriptions.push(
        vscode.commands.registerCommand("talon-help-scope.openReport", async (report) => {
            const document = await vscode.workspace.openTextDocument({
                content: report,
                language: "markdown",
            });
            await vscode.window.showTextDocument(document, { preview: false });
        })
    );
};
