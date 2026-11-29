using MEService;
using UnityEngine;

public class UIMultiplayerSlider : MonoBehaviourExt
{
	public GameObject heroControllerGO;

	public WindowExt fifthLevelMessage;

	public Transform tweenObject;

	public Vector3 from;

	public Vector3 to;

	public UILabel playersLabel;

	private int activePlayers;

	private bool shown;

	private Vector3 pos;

	private int currentCheckGroup;

	public UIMultiplayerButton[] groupsButtons;

	private float checkPlayersCurrentTime;

	private float checkPlayersTime = 5f;

	private uint getCurrentGroupId()
	{
		return NetworkSolutionMatching.getGroupKey((uint)groupsButtons[currentCheckGroup - 1].groupId);
	}

	public void OnEnable()
	{
		Binding.OnInternetStateChanged += onInternetStateChanged;
		onInternetStateChanged(Service.instance.internetState);
		OnLocalize(Localization.instance);
	}

	public void OnDisable()
	{
		Binding.OnInternetStateChanged -= onInternetStateChanged;
		if (shown)
		{
			OnToggleDo();
		}
	}

	private void onInternetStateChanged(InternetState state)
	{
		if (state != InternetState.Connected)
		{
			OnCloseWin();
		}
	}

	public void findActivityForGroupFailed(string error)
	{
		NetworkSolutionMatching.activityFindInProgress = false;
	}

	public void findActivityForGroupFinished(int activity)
	{
		if (currentCheckGroup > 0)
		{
			groupsButtons[currentCheckGroup - 1].updateActivity(activity);
			NetworkSolutionMatching.activityFindInProgress = false;
			OnLocalize(Localization.instance);
		}
	}

	public void OnLocalize(Localization loc)
	{
		playersLabel.text = Localization.instance.Get("Multiplayer.slider.activity").Replace("##", activePlayers.ToString());
	}

	public void Update()
	{
		if (!(Time.time > checkPlayersCurrentTime))
		{
			return;
		}
		checkPlayersCurrentTime = Time.time + checkPlayersTime;
		if (!NetworkSolutionMatching.activityFindInProgress)
		{
			currentCheckGroup++;
			if (currentCheckGroup > groupsButtons.Length)
			{
				currentCheckGroup = 1;
			}
			NetworkSolutionMatching.activityFindInProgress = true;
		}
	}

	private void onGameCenterAuth(bool result)
	{
		if (result)
		{
			shown = false;
			OnToggleDo();
		}
	}

	public void OnToggleDo()
	{
		if (PlayerPrefsExt.GetInt("Level5Completed", 0) == 0)
		{
			fifthLevelMessage.showExt();
		}
		else if (Service.instance.internetState != InternetState.Connected)
		{
			ShopMainBridge.ShowNeedInternet();
		}
		else if (!shown)
		{
			shown = true;
			SendMessage("OnTriggerSlider", this, SendMessageOptions.DontRequireReceiver);
			updateShown();
		}
	}

	public void OnCloseWin()
	{
		if (shown)
		{
			shown = false;
			SendMessage("CloseWindow", SendMessageOptions.DontRequireReceiver);
			updateShown();
		}
	}

	private void updateShown()
	{
		if (shown)
		{
			pos = to;
		}
		else
		{
			pos = from;
		}
		TweenPosition tweenPosition = TweenPosition.Begin(tweenObject.gameObject, 0.5f, pos);
		tweenPosition.method = UITweener.Method.EaseInOut;
		if (heroControllerGO != null)
		{
			heroControllerGO.SendMessage("OnToggleDo", shown, SendMessageOptions.DontRequireReceiver);
		}
	}
}
