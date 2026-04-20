class ConfigurationError(Exception):
    pass


class AppealError(Exception):
    pass


class AppealChannelNotFoundError(AppealError):
    pass


class AppealIdRequiredError(AppealError):
    pass


class AppealNotFoundError(AppealError):
    pass


class InvalidAppealIdError(AppealError):
    pass
