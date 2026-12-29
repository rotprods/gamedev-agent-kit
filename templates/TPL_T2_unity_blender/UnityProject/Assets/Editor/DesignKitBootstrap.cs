#if UNITY_EDITOR
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

/// <summary>
/// Menu: Tools > GameDev Hub > Bootstrap Design Kit Scene.
/// Builds a floor and five placeholder props, then saves the scene.
/// </summary>
public static class DesignKitBootstrap
{
    const string ScenePath = "Assets/Scenes/DesignKit_Sandbox.unity";

    [MenuItem("Tools/GameDev Hub/Bootstrap Design Kit Scene")]
    public static void Bootstrap()
    {
        var scene = EditorSceneManager.NewScene(NewSceneSetup.DefaultGameObjects, NewSceneMode.Single);

        var floor = GameObject.CreatePrimitive(PrimitiveType.Plane);
        floor.name = "Floor_Proto";
        floor.transform.localScale = new Vector3(4f, 1f, 4f);

        string[] names = { "Prop_A", "Prop_B", "Prop_C", "Prop_D", "Prop_E" };
        for (int i = 0; i < names.Length; i++)
        {
            var cube = GameObject.CreatePrimitive(PrimitiveType.Cube);
            cube.name = names[i];
            cube.transform.position = new Vector3((i - 2) * 1.5f, 0.5f, 2f);
        }

        System.IO.Directory.CreateDirectory("Assets/Scenes");
        EditorSceneManager.SaveScene(scene, ScenePath);
        AssetDatabase.Refresh();
        Debug.Log($"[GameDev Hub] Design Kit scene saved: {ScenePath}");
    }
}
#endif
