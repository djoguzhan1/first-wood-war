using UnityEngine;

public class DownloadObb : MonoBehaviourExt
{
	public GameObject backImage;

	public GUIText text;

	public Texture[] references;

	public AudioClip[] referencesSounds;

	private string expPath;

	private bool downloadStarted;

	private bool downloadOBBStarted;

	private WWW www;

	private void Start()
	{
		Object.DontDestroyOnLoad(base.gameObject);
		EtceteraExt.ShowIndicator();
		backImage.SetActive(value: true);
	}

	private void Update()
	{
		if (!GooglePlayDownloader.RunningOnAndroid())
		{
			runMain();
			return;
		}
		expPath = GooglePlayDownloader.GetExpansionFilePath();
		if (expPath == null)
		{
			showError("External storage not available");
			return;
		}
		string mainOBBPath = GooglePlayDownloader.GetMainOBBPath(expPath);
		string patchOBBPath = GooglePlayDownloader.GetPatchOBBPath(expPath);
		if (downloadStarted && www != null)
		{
			if (www.error != null)
			{
				showError("Downloading error: " + www.error);
			}
			if (www.isDone && www.error == null)
			{
				www = null;
				runMain();
				return;
			}
		}
		if (mainOBBPath != null)
		{
			if (!downloadStarted)
			{
				downloadStarted = true;
				loadMainLevel(mainOBBPath);
			}
		}
		else if ((mainOBBPath == null || patchOBBPath == null) && !downloadOBBStarted)
		{
			downloadOBBStarted = true;
			GooglePlayDownloader.FetchOBB();
		}
	}

	private void loadMainLevel(string mainPath)
	{
		string url = "file://" + mainPath;
		www = WWW.LoadFromCacheOrDownload(url, 0);
	}

	private void showError(string error)
	{
		if (text != null)
		{
			text.text = error;
		}
	}

	private void runMain()
	{
		EtceteraExt.HideIndicator();
		Texture[] array = references;
		foreach (Texture assetToUnload in array)
		{
			Resources.UnloadAsset(assetToUnload);
		}
		AudioClip[] array2 = referencesSounds;
		foreach (AudioClip assetToUnload2 in array2)
		{
			Resources.UnloadAsset(assetToUnload2);
		}
		Resources.UnloadUnusedAssets();
		Debug.LogError("Loading main");
		Application.LoadLevel("main");
		Object.Destroy(base.gameObject);
	}
}
