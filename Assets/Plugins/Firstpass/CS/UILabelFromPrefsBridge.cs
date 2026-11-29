public class UILabelFromPrefsBridge : MonoBehaviourExt
{
	public enum BridgePlace
	{
		Main,
		Append
	}

	public BridgePlace bridgePlace;

	private string _text = string.Empty;

	private bool inited;

	public string text
	{
		get
		{
			if (!inited)
			{
				return string.Empty;
			}
			return _text;
		}
		set
		{
			_text = value;
			inited = true;
			GetComponent<UIPrefs>().OnSetValue();
		}
	}
}
